"""Roteiro de verificação das mudanças da substitutiva no backend real.

Cobre fotos, mensagens, notificações e compras (add-order-photos,
add-order-messages, add-notification-center, add-suppliers-purchasing),
incluindo as recusas de segurança feitas pelo próprio backend.

Nenhuma credencial fica no código nem aparece na tela: as senhas vêm de
arquivos locais (``email senha`` por linha), lidos aqui dentro.

Uso:
    python -m tools.verify_collab_live --demo
    python -m tools.verify_collab_live --xano --colaboradores ARQ --clientes ARQ2

``--colaboradores``: a primeira linha precisa ser da atendente (ou do administrador).
``--clientes``: usa a primeira cliente da lista que tenha uma ordem não cancelada.

Dados criados no Xano: duas fotos (removidas no fim), duas mensagens, um
fornecedor fictício (desativado no fim), um pedido cancelado e um pedido
recebido de 1 unidade (a peça ganha 1 no estoque).
"""

from __future__ import annotations

import argparse
import asyncio
import pathlib
import struct
import sys
import time
import zlib

import httpx

from assistencia_tech.config import Settings
from assistencia_tech.data.demo import build_demo_gateway
from assistencia_tech.data.demo.users import DEMO_PASSWORDS
from assistencia_tech.data.factory import build_gateway
from assistencia_tech.data.request_context import current_backend_token, use_backend_token
from assistencia_tech.data.xano.tls import system_ssl_context
from assistencia_tech.models import OrderStatus
from assistencia_tech.services import (
    AuthService,
    InventoryService,
    MessageService,
    NotificationService,
    PhotoService,
    PortalService,
    PurchasingService,
)

XANO_BASE_URL = "https://x8ki-letl-twmt.n7.xano.io"


class Check:
    def __init__(self) -> None:
        self.failures = 0

    def __call__(self, ok: bool, text: str) -> None:
        print(f"  [{'OK ' if ok else 'ERRO'}] {text}")
        self.failures += not ok


def tiny_png() -> bytes:
    """PNG 8x8 verde gerado na hora (nenhum arquivo externo)."""
    raw = b"".join(b"\x00" + b"\x00\xc0\x60" * 8 for _ in range(8))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def fictitious_cnpj(seed: int) -> str:
    base = [int(d) for d in f"{seed % 10**8:08d}0001"]
    for weights in ([5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2], [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]):
        rest = sum(d * w for d, w in zip(base, weights)) % 11
        base.append(0 if rest < 2 else 11 - rest)
    return "".join(map(str, base))


async def denied(coro) -> bool:
    try:
        await coro
    except Exception:  # noqa: BLE001 - qualquer recusa do backend serve
        return True
    return False


async def login(gw, email: str, password: str):
    _, principal = await AuthService(gw).login(email, password)
    return current_backend_token(), principal


def read_credentials(path: pathlib.Path) -> list[tuple[str, str]]:
    pairs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2 and not line.startswith("#"):
            pairs.append((parts[0].strip(), parts[1].strip()))
    return pairs


async def run(gw, staff: tuple[str, str], clients: list[tuple[str, str]], live: bool) -> int:
    check = Check()
    desk_token, desk = await login(gw, *staff)
    print(f"Equipe: {desk.name} ({desk.role.value})")

    client_token = client = order = None
    for pair in clients:
        client_token, client = await login(gw, *pair)
        mine = await PortalService(gw, client).my_orders()
        order = next((o.order for o in mine if o.order.status != OrderStatus.CANCELLED), None)
        if order:
            break
    if order is None:
        print("Nenhuma cliente da lista tem ordem não cancelada.", file=sys.stderr)
        return 2
    code = order.code
    print(f"Cliente: {client.name} | ordem {code} ({order.status.value})")

    def as_desk():
        use_backend_token(desk_token)
        return desk

    def as_client():
        use_backend_token(client_token)
        return client

    print("\nFotos")
    png = tiny_png()
    shown = await PhotoService(gw, as_desk()).add(code, "verificacao.png", png, "Entrada", "Roteiro: visível", True)
    hidden = await PhotoService(gw, as_desk()).add(code, "interna.png", png, "Diagnóstico", "Roteiro: interna", False)
    staff_ids = {p.id for p in await PhotoService(gw, as_desk()).list(code)}
    check({shown.id, hidden.id} <= staff_ids, "equipe vê as duas fotos")
    seen = await PhotoService(gw, as_client()).for_client(code)
    check(shown.id in {p.id for p in seen} and hidden.id not in {p.id for p in seen},
          "cliente vê só a foto marcada como visível")
    url = next((p.url for p in seen if p.id == shown.id), "")
    if live:
        with httpx.Client(verify=system_ssl_context(), timeout=30) as http:
            got = http.get(url)
        check(got.status_code == 200 and got.content[:8] == png[:8], "link assinado devolve a imagem")
        check(await denied(gw.photos.list(code)), "backend recusa a lista da equipe com o token da cliente")
    else:
        check(url.startswith("data:image/png"), "foto servida como imagem")
    check(await denied(PhotoService(gw, as_desk()).add(code, "x.png", b"nao-e-imagem", "Entrada", "", True)),
          "arquivo que não é imagem é recusado")

    print("\nMensagens")
    stamp = time.strftime("%H:%M:%S")
    sent = await MessageService(gw, as_desk()).send(code, f"Roteiro {stamp}: seu aparelho está na bancada.")
    check(sent.id in {m.id for m in await MessageService(gw, as_client()).client_list(code)},
          "cliente lê a mensagem da equipe")
    reply = await MessageService(gw, as_client()).client_send(code, f"Roteiro {stamp}: obrigada!", order.status)
    check(reply.from_client and reply.id in {m.id for m in await MessageService(gw, as_desk()).list(code)},
          "equipe lê a resposta da cliente")
    if live:
        check(await denied(gw.messages.list(code)), "backend recusa a conversa da equipe com o token da cliente")

    print("\nNotificações")
    desk_notes = await NotificationService(gw, as_desk()).mine()
    check(any(n.link.endswith(code) and not n.read for n in desk_notes), "equipe recebeu o aviso da mensagem")
    client_notes = await NotificationService(gw, as_client()).mine()
    check(any(code in n.link and not n.read for n in client_notes), "cliente recebeu o aviso da mensagem")
    await NotificationService(gw, as_client()).mark_read()
    check(not any(not n.read for n in await NotificationService(gw, as_client()).mine()),
          "marcar todas como lidas zera o contador")

    print("\nCompras")
    buyer = PurchasingService(gw, as_desk())
    supplier = await buyer.add_supplier({"name": f"Fornecedor do roteiro {stamp} (fictício)",
                                         "cnpj": fictitious_cnpj(int(time.time())), "email": "",
                                         "phone": "", "lead_days": "3"})
    part = (await InventoryService(gw, as_desk()).list())[0]
    before = part.quantity
    line = [{"part_id": part.id, "quantity": "1", "unit_cost": "10,00"}]
    cancelled = await buyer.cancel((await buyer.create(supplier.id, line, "Roteiro: cancelar")).id,
                                   "Roteiro de verificação")
    check(cancelled.status.value == "Cancelado", f"pedido {cancelled.number} cancelado")
    received = await buyer.receive((await buyer.create(supplier.id, line, "Roteiro: receber")).id)
    after = next(p for p in await InventoryService(gw, as_desk()).list() if p.id == part.id).quantity
    check(received.status.value == "Recebido" and after == before + 1,
          f"pedido {received.number} recebido: {part.code} {before} → {after}")
    check(await denied(buyer.receive(received.id)), "receber de novo é recusado")
    if live:
        use_backend_token(client_token)
        check(await denied(gw.purchasing.suppliers()), "backend recusa fornecedores com o token da cliente")
    for photo_id in (shown.id, hidden.id):
        await PhotoService(gw, as_desk()).delete(code, photo_id)
    await PurchasingService(gw, as_desk()).set_supplier_active(supplier.id, False)
    print("\nLimpeza: fotos removidas e fornecedor do roteiro desativado.")

    print(f"\n{'Tudo certo.' if not check.failures else f'{check.failures} verificação(ões) falharam.'}")
    return 1 if check.failures else 0


async def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--demo", action="store_true", help="ensaio no modo demonstração (memória)")
    target.add_argument("--xano", action="store_true", help="verificar no backend Xano")
    parser.add_argument("--colaboradores", type=pathlib.Path, help="arquivo 'email senha': atendente primeiro")
    parser.add_argument("--clientes", type=pathlib.Path, help="arquivo 'email senha' de clientes de teste")
    args = parser.parse_args(argv)
    if args.demo:
        gw = build_demo_gateway()
        staff = ("atendimento@assistencia.test", DEMO_PASSWORDS["atendimento@assistencia.test"])
        clients = [("marina@example.test", DEMO_PASSWORDS["marina@example.test"])]
    else:
        if not args.colaboradores or not args.clientes:
            parser.error("--xano exige --colaboradores e --clientes")
        gw = build_gateway(Settings(data_source="xano", xano_base_url=XANO_BASE_URL))
        staff = read_credentials(args.colaboradores)[0]
        clients = read_credentials(args.clientes)
    return await run(gw, staff, clients, live=args.xano)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
