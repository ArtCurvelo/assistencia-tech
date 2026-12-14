"""Atualização geral das ordens de vitrine: ficha do técnico, conversa, avaliações e atrasos.

Cada ordem não cancelada recebe:
- foto de entrada (visível ao cliente), enviada pelo balcão;
- foto do diagnóstico (interna), enviada pelo técnico, quando a ordem já passou da análise;
- diagnóstico técnico, quando falta e a etapa permite;
- uma mensagem do técnico para o cliente.

As ordens atrasadas saem do atraso pelo desfecho escolhido para cada uma (cancelada,
nova previsão, concluída, paga, entregue). Tudo passa pelos serviços da aplicação: as
regras, o histórico e os avisos são os mesmos do uso normal. Ordens já canceladas não
mudam (o sistema não aceita foto nem edição nelas).

Sem ``--aplicar`` nada é gravado: o script só lê e mostra o plano.

Uso:
    python -m tools.update_showcase_orders --demo [--aplicar]          # ensaio em memória
    python -m tools.update_showcase_orders --xano --colaboradores ARQ  # simulação (só leitura)
    python -m tools.update_showcase_orders --xano --colaboradores ARQ --aplicar

``ARQ``: arquivo local, fora do repositório, com ``email senha`` por linha: primeiro a
atendente ou o administrador, depois os técnicos. As senhas nunca são exibidas.
"""

from __future__ import annotations

import argparse
import asyncio
import pathlib
import random
import sys
from dataclasses import dataclass, field
from datetime import date

from assistencia_tech.config import Settings
from assistencia_tech.data.demo import build_demo_gateway
from assistencia_tech.data.demo.users import DEMO_PASSWORDS
from assistencia_tech.data.factory import build_gateway
from assistencia_tech.data.request_context import use_backend_token
from assistencia_tech.domain.clock import now_brt
from assistencia_tech.domain.deadlines import is_overdue
from assistencia_tech.domain.order_workflow import BUDGET_EDITABLE
from assistencia_tech.domain.pricing import compute_totals
from assistencia_tech.models.entities import OrderStatus as S
from assistencia_tech.services import EquipmentService, OrderService, PortalService
from assistencia_tech.services.collab import MessageService, PhotoService
from tools.seed_showcase import XANO_BASE_URL, Actor, Seeder, read_credentials
from tools.showcase_photos import defect_for, diagnosis_photo, entry_photo

# ----------------------------------------------------------------------
# Desfechos das ordens atrasadas (e das concluídas sem pagamento) no Xano
# ----------------------------------------------------------------------
XANO_OUTCOMES: dict[str, tuple[str, str]] = {
    "OS-2026-00024": ("cancelar", "Cliente desistiu do reparo e retirou o equipamento."),
    "OS-2026-00021": ("cancelar", "Peça fora de linha; o cliente optou por não fazer o reparo."),
    "OS-2026-00020": ("cancelar", "Cliente não respondeu ao orçamento em 30 dias."),
    "OS-2026-00023": ("analisar", "18/12/2026"),
    "OS-2026-00022": ("orcar", "19/12/2026"),
    "OS-2026-00019": ("nova_previsao", "17/12/2026"),
    "OS-2026-00018": ("concluir_entregar", ""),
    "OS-2026-00015": ("concluir_entregar", ""),
    "OS-2026-00017": ("concluir_pagar", ""),
    "OS-2026-00016": ("pagar_entregar", ""),
    "OS-2026-00014": ("pagar_entregar", ""),
    "OS-2026-00013": ("pagar", ""),
}

PAYMENT_METHODS = ("PIX", "Cartão de crédito", "Cartão de débito", "Dinheiro")

# ----------------------------------------------------------------------
# Textos (por defeito desenhado na foto)
# ----------------------------------------------------------------------
DIAGNOSIS = {
    "tela": "Display com trincas a partir do ponto de impacto e touch sem resposta na região afetada. "
            "Placa e bateria testadas sem falhas. Indicada a troca do conjunto da tela.",
    "imagem": "Cabo flat do display com desgaste na dobradiça, causando a imagem piscando ao mover a tampa. "
              "Painel testado com monitor externo, sem defeito. Indicada a troca do cabo flat.",
    "conector": "Conector de carga com oxidação e pinos desalinhados; o aparelho não reconhece o carregador. "
                "Bateria em bom estado. Indicada a troca do conector de carga.",
    "bateria": "Bateria com saúde abaixo de 70% e leve estufamento. Placa sem sinais de dano. "
               "Indicada a troca da bateria por uma nova.",
    "teclado": "Teclado com resíduo de líquido sob as teclas, causando falha em várias delas. "
               "Placa limpa e sem oxidação. Indicada a troca do teclado.",
    "hdmi": "Porta HDMI com pino solto, sem sinal de vídeo. Restante da placa sem falhas. "
            "Indicada a troca da porta HDMI.",
    "aquecimento": "Dissipador obstruído por poeira e pasta térmica ressecada; temperatura acima do normal "
                   "em uso. Indicada limpeza interna completa e troca da pasta térmica.",
    "poeira": "Acúmulo de poeira no cooler e nas entradas de ar, provocando desligamento por "
              "superaquecimento. Indicada limpeza interna e troca da pasta térmica.",
    "fonte": "Fonte de alimentação com capacitor estufado, sem entregar tensão estável. Placa-mãe testada "
             "com outra fonte e funcionando. Indicada a troca da fonte.",
    "agua": "Oxidação na placa causada pelo contato com líquido, principalmente perto do conector e da "
            "bateria. Indicada limpeza química da placa e troca dos componentes oxidados.",
    "geral": "Testes de bancada realizados: alimentação, placa e componentes principais. Defeito localizado "
             "e confirmado; detalhes e fotos registrados nesta ordem.",
}
ENTRY_CAPTION = {
    "tela": "Tela trincada na entrada", "imagem": "Tela na entrada, imagem falhando",
    "conector": "Aparelho na entrada; conector de carga", "bateria": "Aparelho na entrada; bateria",
    "teclado": "Teclado na entrada, com resíduo", "hdmi": "Console na entrada; porta HDMI",
    "aquecimento": "Console na entrada, com poeira", "poeira": "Gabinete aberto na entrada, com poeira",
    "fonte": "Gabinete aberto na entrada; fonte",
    "agua": "Aparelho na entrada, após contato com água", "geral": "Aparelho na entrada",
}
DIAG_CAPTION = {
    "tela": "Placa conferida após abrir a tela", "imagem": "Placa e cabo flat no diagnóstico",
    "conector": "Oxidação na região do conector", "bateria": "Placa sem danos; bateria a trocar",
    "teclado": "Placa sem oxidação sob o teclado", "hdmi": "Placa na região da porta HDMI",
    "aquecimento": "Placa com marca de aquecimento", "poeira": "Placa com marca de aquecimento",
    "fonte": "Componente queimado na fonte",
    "agua": "Oxidação na placa", "geral": "Placa conferida no diagnóstico",
}
SERVICE_ITEM = {
    "tela": ("Troca do conjunto da tela", "380,00"), "imagem": ("Troca do cabo flat do display", "180,00"),
    "conector": ("Troca do conector de carga", "150,00"), "bateria": ("Troca da bateria", "220,00"),
    "teclado": ("Troca do teclado", "260,00"), "hdmi": ("Troca da porta HDMI", "240,00"),
    "aquecimento": ("Limpeza interna e troca da pasta térmica", "160,00"),
    "poeira": ("Limpeza interna e troca da pasta térmica", "150,00"), "fonte": ("Troca da fonte", "290,00"),
    "agua": ("Limpeza química da placa e troca de componentes", "280,00"),
    "geral": ("Reparo na placa", "220,00"),
}


CLIENT_REPLIES = {
    "entregue": ["Recebi o aparelho e está funcionando perfeitamente. Obrigado pelo atendimento!",
                 "Tudo certo por aqui, obrigado pela atenção e pela agilidade."],
    "pronto": ["Ótimo! Passo aí para retirar amanhã à tarde.", "Que bom, obrigado! Vou buscar ainda esta semana."],
    "orcamento": ["Obrigado, vou olhar o orçamento no portal e já respondo."],
    "andamento": ["Obrigado pelo retorno, fico no aguardo.", "Beleza, obrigado por avisar!"],
}
RATINGS = [
    (10, "Atendimento excelente, explicaram tudo antes de fazer o reparo."),
    (10, "Rápido e transparente. O portal ajudou muito a acompanhar."),
    (9, "Muito bom, o aparelho voltou funcionando como novo."),
    (9, "Gostei de receber as mensagens do técnico durante o conserto."),
    (8, "Bom serviço, só demorou um pouco mais do que o previsto."),
    (7, "Resolveu o problema, mas o prazo poderia ser menor."),
]


def client_reply(status: S, action: str, rng: random.Random) -> str:
    if status == S.DELIVERED or action in ("concluir_entregar", "pagar_entregar"):
        key = "entregue"
    elif status == S.DONE or action in ("concluir_pagar", "pagar"):
        key = "pronto"
    elif status == S.AWAITING_APPROVAL or action == "orcar":
        key = "orcamento"
    else:
        key = "andamento"
    return rng.choice(CLIENT_REPLIES[key])


def technician_message(status: S, action: str) -> str:
    if action in ("concluir_entregar", "concluir_pagar") or status in (S.DONE,):
        return "Reparo concluído e aparelho testado por uma hora sem falhas. Já pode retirar na loja."
    if action == "cancelar":
        return "Fiz a avaliação inicial do aparelho e registrei tudo na ordem. Qualquer dúvida, é só chamar por aqui."
    if action == "analisar" or status in (S.RECEIVED, S.REQUESTED):
        return "Recebi o seu aparelho e já comecei a análise. Assim que terminar, mando o orçamento por aqui."
    if action == "orcar" or status == S.AWAITING_APPROVAL:
        return "Terminei o diagnóstico e o orçamento está no portal. O reparo começa assim que você aprovar."
    if status == S.ANALYSIS:
        return "Estou com o aparelho na bancada fazendo os testes. Fotos do diagnóstico registradas na ordem."
    if status == S.REPAIR:
        return "Peça separada e reparo em andamento. Aviso por aqui quando terminar os testes."
    return "Serviço finalizado e registrado na ordem. Obrigado pela confiança, e qualquer coisa estamos à disposição."


# ----------------------------------------------------------------------
# Plano
# ----------------------------------------------------------------------
@dataclass
class Step:
    code: str
    status: S
    kind: str
    problem: str
    tech_id: str | None
    entry_photo: bool = False
    diag_photo: bool = False
    diagnosis: bool = False
    message: bool = False
    client_id: str = ""
    client_reply: bool = False
    rating: bool = False
    action: str = ""
    detail: str = ""
    notes: list[str] = field(default_factory=list)


def demo_outcomes(orders) -> dict[str, tuple[str, str]]:
    """No ensaio em memória os códigos são outros: um desfecho de cada tipo, pelo status."""
    today = now_brt().date()
    by_status = {
        S.RECEIVED: [("analisar", "28/12/2026"), ("cancelar", "Cliente desistiu do reparo.")],
        S.ANALYSIS: [("orcar", "29/12/2026"), ("cancelar", "Peça fora de linha.")],
        S.AWAITING_APPROVAL: [("nova_previsao", "27/12/2026")],
        S.REPAIR: [("concluir_entregar", ""), ("concluir_pagar", "")],
        S.DONE: [("pagar_entregar", ""), ("pagar", "")],
    }
    out = {}
    for order in orders:
        options = by_status.get(order.status)
        if options and (is_overdue(order, today) or order.status in (S.REPAIR, S.DONE)):
            out[order.code] = options.pop(0)
    return out


async def build_plan(gw, staff: Actor, outcomes: dict[str, tuple[str, str]], *, photos: bool = False,
                     client_ids: frozenset[str] = frozenset()) -> list[Step]:
    use_backend_token(staff.token)
    orders = await OrderService(gw, staff.principal).list()
    equipment = {e.id: e for e in await EquipmentService(gw, staff.principal).list()}
    plan = []
    for order in sorted(orders, key=lambda o: o.code):
        eq = equipment.get(order.equipment_id)
        step = Step(order.code, order.status, eq.kind if eq else "Outro", order.problem, order.technician_id)
        action, detail = outcomes.get(order.code, ("", ""))
        step.action, step.detail = action, detail
        step.client_id = order.client_id
        if order.status == S.CANCELLED:
            step.notes.append("já cancelada: o sistema não aceita foto nem edição")
            plan.append(step)
            continue
        photos = await PhotoService(gw, staff.principal).list(order.code)
        stages = {p.stage.value for p in photos}
        messages = await MessageService(gw, staff.principal).list(order.code)
        step.entry_photo = photos and "Entrada" not in stages
        advanced = order.status not in (S.REQUESTED, S.RECEIVED) or (action == "analisar" and order.technician_id)
        step.diag_photo = photos and advanced and "Diagnóstico" not in stages and action != "cancelar"
        will_be_editable = order.status in BUDGET_EDITABLE or (action == "analisar" and order.technician_id)
        step.diagnosis = not order.diagnosis.strip() and will_be_editable and action != "cancelar"
        step.message = not any(not m.from_client for m in messages)
        has_account = order.client_id in client_ids
        step.client_reply = has_account and action != "cancelar" and not any(m.from_client for m in messages)
        ends_delivered = order.status == S.DELIVERED or action in ("concluir_entregar", "pagar_entregar")
        step.rating = has_account and ends_delivered and order.rating is None
        if not order.technician_id:
            step.notes.append("sem técnico atribuído")
            if action in ("analisar", "orcar", "concluir_entregar", "concluir_pagar"):
                step.action, step.detail = "", ""
                step.notes.append("desfecho não aplicado: a etapa técnica precisa do técnico da ordem")
        plan.append(step)
    return plan


def describe(step: Step) -> str:
    parts = []
    if step.entry_photo:
        parts.append("foto de entrada")
    if step.diag_photo:
        parts.append("foto do diagnóstico")
    if step.diagnosis:
        parts.append("diagnóstico")
    if step.message:
        parts.append("mensagem do técnico")
    if step.client_reply:
        parts.append("resposta do cliente")
    if step.rating:
        parts.append("avaliação do cliente")
    labels = {
        "cancelar": "→ Cancelado", "analisar": "→ Em análise + previsão", "orcar": "→ orçamento + Aguardando aprovação",
        "nova_previsao": "→ nova previsão", "concluir_entregar": "→ Concluído + pago + Entregue",
        "concluir_pagar": "→ Concluído + pago", "pagar_entregar": "→ pago + Entregue", "pagar": "→ pago",
    }
    if step.action:
        parts.append(labels[step.action] + (f" ({step.detail})" if step.detail else ""))
    text = ", ".join(parts) or "nada a fazer"
    if step.notes:
        text += "  [" + "; ".join(step.notes) + "]"
    return f"{step.code} {step.status.value:<22} {step.kind:<10} {text}"


# ----------------------------------------------------------------------
# Execução
# ----------------------------------------------------------------------
def photo_file(folder: pathlib.Path | None, kind: str, defect: str, stage: str, seed: int) -> bytes | None:
    """Imagem da pasta ``--fotos``: ``<tipo>-<defeito>-<etapa>[-N].jpg``, com recuos para nomes mais gerais.

    Ex.: ``celular-tela-entrada.jpg``, ``celular-tela-entrada-2.jpg``, ``celular-entrada.jpg``,
    ``placa-oxidacao-diagnostico.jpg``. Sem arquivo compatível, usa a imagem desenhada.
    """
    if folder is None:
        return None
    k = {"Celular": "celular", "Tablet": "tablet", "Notebook": "notebook", "Computador": "computador",
         "Console": "console"}.get(kind, "outro")
    names = [f"{k}-{defect}-{stage}", f"{k}-{stage}"]
    if stage == "diagnostico":
        burnt = defect in ("poeira", "aquecimento", "fonte", "hdmi", "teclado", "geral")
        names += [f"placa-{'queimada' if burnt else 'oxidacao'}-diagnostico", "placa-diagnostico"]
    for name in names:
        files = sorted(f for f in folder.iterdir()
                       if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
                       and (f.stem.lower() == name or f.stem.lower().startswith(name + "-")))
        if files:
            return _as_jpeg(files[seed % len(files)])
    return None


def _as_jpeg(path: pathlib.Path) -> bytes:
    """JPEG de até 1600 px, bem abaixo do limite de 5 MB por foto, sem metadados do arquivo original."""
    import io

    from PIL import Image

    with Image.open(path) as img:
        img = img.convert("RGB")
        img.thumbnail((1600, 1600))
        out = io.BytesIO()
        img.save(out, "JPEG", quality=85)
    return out.getvalue()


class Updater:
    def __init__(self, gw, staff: Actor, technicians: dict[str, Actor], log=print,
                 photos: pathlib.Path | None = None, clients: dict[str, Actor] | None = None):
        self.gw, self.staff, self.techs, self.log = gw, staff, technicians, log
        self.clients = clients or {}
        self.photos = photos
        self.rng = random.Random(20261214)

    def _image(self, step: Step, defect: str, stage: str, seed: int) -> tuple[str, bytes]:
        data = photo_file(self.photos, step.kind, defect, stage, seed)
        if data is None:
            draw = entry_photo if stage == "entrada" else diagnosis_photo
            data = draw(step.kind, step.problem, seed)
        ext = "png" if data[:4] == b"\x89PNG" else "webp" if data[8:12] == b"WEBP" else "jpg"
        return f"{stage}.{ext}", data

    def _as(self, actor: Actor):
        use_backend_token(actor.token)
        return actor.principal

    def _tech(self, step: Step) -> Actor:
        return self.techs.get(step.tech_id or "") or self.staff

    async def apply(self, step: Step, seed: int) -> None:
        defect = defect_for(step.kind, step.problem)
        tech = self._tech(step)
        if step.entry_photo:
            name, data = self._image(step, defect, "entrada", seed)
            await PhotoService(self.gw, self._as(self.staff)).add(
                step.code, name, data, "Entrada", ENTRY_CAPTION[defect], True)
        if step.action == "analisar":
            await OrderService(self.gw, self._as(tech)).change_status(step.code, "Em análise")
        if step.diag_photo:
            name, data = self._image(step, defect, "diagnostico", seed)
            await PhotoService(self.gw, self._as(tech)).add(
                step.code, name, data, "Diagnóstico", DIAG_CAPTION[defect], False)
        if step.diagnosis:
            await OrderService(self.gw, self._as(tech)).record_diagnosis(step.code, DIAGNOSIS[defect])
        if step.message:
            await MessageService(self.gw, self._as(tech)).send(step.code, technician_message(step.status, step.action))
        client = self.clients.get(step.client_id)
        if step.client_reply and client:
            await MessageService(self.gw, self._as(client)).client_send(
                step.code, client_reply(step.status, step.action, self.rng))
        await self._outcome(step, tech, defect)
        if step.rating and client:
            score, comment = self.rng.choice(RATINGS)
            await PortalService(self.gw, self._as(client)).rate(step.code, score, comment)

    async def _pay(self, code: str) -> None:
        order = await OrderService(self.gw, self._as(self.staff)).get(code)
        balance = compute_totals(order).balance
        if balance > 0:
            await OrderService(self.gw, self._as(self.staff)).add_payment(
                code, {"amount": f"{balance:.2f}".replace(".", ","), "method": self.rng.choice(PAYMENT_METHODS)})

    async def _outcome(self, step: Step, tech: Actor, defect: str) -> None:
        a, code = step.action, step.code
        staff = lambda: OrderService(self.gw, self._as(self.staff))  # noqa: E731
        if a == "cancelar":
            await staff().change_status(code, "Cancelado", step.detail)
        elif a == "analisar":
            await staff().set_due_date(code, step.detail)
        elif a == "orcar":
            description, price = SERVICE_ITEM[defect]
            order = await staff().get(code)
            if not order.items:
                await OrderService(self.gw, self._as(tech)).add_item(
                    code, {"kind": "Serviço", "description": description, "quantity": "1", "unit_price": price})
            await OrderService(self.gw, self._as(tech)).change_status(code, "Aguardando aprovação")
            await staff().set_due_date(code, step.detail)
        elif a == "nova_previsao":
            await staff().set_due_date(code, step.detail)
        elif a in ("concluir_entregar", "concluir_pagar"):
            await OrderService(self.gw, self._as(tech)).change_status(code, "Concluído")
            await self._pay(code)
            if a == "concluir_entregar":
                await staff().change_status(code, "Entregue")
        elif a in ("pagar_entregar", "pagar"):
            await self._pay(code)
            if a == "pagar_entregar":
                await staff().change_status(code, "Entregue")


async def login_clients(gw, pairs: list[tuple[str, str]]) -> dict[str, Actor]:
    """Clientes de teste com conta no portal, pelo id do cliente. Conta que não entra é ignorada."""
    seeder = Seeder(gw, log=lambda *_: None)
    out = {}
    for pair in pairs:
        try:
            actor = await seeder.login(*pair)
        except Exception as exc:
            print(f"  cliente {pair[0]} não entrou: {getattr(exc, 'user_message', exc)}")
            continue
        if actor.principal.client_id:
            out[actor.principal.client_id] = actor
    return out


async def login_all(gw, pairs: list[tuple[str, str]]) -> tuple[Actor, dict[str, Actor]]:
    seeder = Seeder(gw, log=lambda *_: None)
    staff = await seeder.login(*pairs[0])
    techs = {}
    for pair in pairs[1:]:
        actor = await seeder.login(*pair)
        if actor.principal.technician_id:
            techs[actor.principal.technician_id] = actor
    return staff, techs


async def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--demo", action="store_true", help="ensaio no modo demonstração (memória)")
    target.add_argument("--xano", action="store_true", help="ordens do backend Xano")
    parser.add_argument("--colaboradores", type=pathlib.Path,
                        help="arquivo local 'email senha': atendente ou administrador primeiro, depois os técnicos")
    parser.add_argument("--aplicar", action="store_true", help="grava de verdade (sem isso, só mostra o plano)")
    parser.add_argument("--clientes", type=pathlib.Path,
                        help="arquivo local 'email senha' dos clientes de teste: resposta na conversa e avaliação")
    parser.add_argument("--com-fotos", action="store_true", help="anexa também as fotos (desligado por padrão)")
    parser.add_argument("--fotos", type=pathlib.Path,
                        help="pasta com as fotos realistas (nomes como celular-tela-entrada.jpg); implica --com-fotos")
    args = parser.parse_args(argv)

    if args.demo:
        gw = build_demo_gateway()
        pairs = [(e, DEMO_PASSWORDS[e]) for e in ("atendimento@assistencia.test", "carlos@assistencia.test",
                                                  "fernanda@assistencia.test", "diego@assistencia.test")]
        client_pairs = [(e, DEMO_PASSWORDS[e]) for e in ("marina@example.test", "camila@example.test")]
    else:
        if not args.colaboradores:
            parser.error("--xano exige --colaboradores")
        gw = build_gateway(Settings(data_source="xano", xano_base_url=XANO_BASE_URL))
        pairs = read_credentials(args.colaboradores)
        client_pairs = read_credentials(args.clientes) if args.clientes else []

    staff, techs = await login_all(gw, pairs)
    clients = await login_clients(gw, client_pairs)
    print(f"Clientes com conta usados: {len(clients)}")
    print(f"Conta da equipe: {staff.principal.name} ({staff.principal.role.value}); "
          f"técnicos com conta: {', '.join(t.principal.name for t in techs.values()) or 'nenhum'}")
    if args.demo:
        use_backend_token(staff.token)
        outcomes = demo_outcomes(await OrderService(gw, staff.principal).list())
    else:
        outcomes = XANO_OUTCOMES
    with_photos = args.com_fotos or args.fotos is not None
    plan = await build_plan(gw, staff, outcomes, photos=with_photos, client_ids=frozenset(clients))
    for step in plan:
        no_tech = step.tech_id and step.tech_id not in techs and step.status != S.CANCELLED
        if no_tech:
            step.notes.append("técnico sem conta no arquivo: a equipe escreve no lugar dele")
        print(describe(step))
    if args.fotos:
        for step in plan:
            if step.status == S.CANCELLED:
                continue
            defect = defect_for(step.kind, step.problem)
            for stage, wanted in (("entrada", step.entry_photo), ("diagnostico", step.diag_photo)):
                if wanted and photo_file(args.fotos, step.kind, defect, stage, 0) is None:
                    print(f"  sem foto na pasta para {step.code}: {step.kind.lower()}-{defect}-{stage} (usa a desenhada)")
    if not args.aplicar:
        print("\nSimulação: nada foi gravado. Rode de novo com --aplicar para gravar.")
        return 0

    updater = Updater(gw, staff, techs, photos=args.fotos, clients=clients)
    failures = 0
    for number, step in enumerate(plan, 1):
        if step.status == S.CANCELLED:
            continue
        try:
            await updater.apply(step, seed=number)
            print(f"  ok   {step.code}")
        except Exception as exc:  # segue com as outras ordens e mostra o motivo
            failures += 1
            print(f"  ERRO {step.code}: {getattr(exc, 'user_message', exc)}")
    use_backend_token(None)
    print(f"\nConcluído: {len(plan) - failures} ordens sem erro, {failures} com erro.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
