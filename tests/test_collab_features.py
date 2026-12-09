"""Fotos, mensagens, notificações e compras no modo demonstração.

Mudanças add-order-photos, add-order-messages, add-notification-center e
add-suppliers-purchasing.
"""

from datetime import datetime

import pytest

from assistencia_tech.data.demo import build_demo_gateway
from assistencia_tech.data.errors import NotFoundError, PermissionDeniedError, ValidationError
from assistencia_tech.domain import notification_rules
from assistencia_tech.domain import photos as photo_rules
from assistencia_tech.domain import purchasing as purchase_rules
from assistencia_tech.domain.clock import BRT
from assistencia_tech.domain.permissions import Principal, Role
from assistencia_tech.models import OrderStatus
from assistencia_tech.models.collab import NotificationKind
from assistencia_tech.models.purchasing import PurchaseStatus, SupplierCreate, normalize_cnpj
from assistencia_tech.services import (
    MessageService,
    NotificationService,
    OrderService,
    PhotoService,
    PortalService,
    PurchasingService,
)

pytestmark = pytest.mark.anyio

AT = datetime(2026, 12, 10, 10, 0, tzinfo=BRT)
ADMIN = Principal("1", "Ana Ribeiro", "a@x.test", Role.ADMIN)
ATTENDANT = Principal("2", "Paulo Nunes", "p@x.test", Role.ATTENDANT)
CARLOS = Principal("3", "Carlos Mendes", "c@x.test", Role.TECHNICIAN, technician_id="1")
FERNANDA = Principal("4", "Fernanda Rocha", "f@x.test", Role.TECHNICIAN, technician_id="2")
MARINA = Principal("6", "Marina Oliveira", "m@x.test", Role.CLIENT, client_id="1")
CAMILA = Principal("7", "Camila Souza", "k@x.test", Role.CLIENT, client_id="3")
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 100
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 100
MARINA_ORDER = "OS-2026-00125"  # Em reparo, técnico Carlos


@pytest.fixture
def gw():
    return build_demo_gateway(lambda: 2026)


# ----------------------------------------------------------------------
# Fotos
# ----------------------------------------------------------------------
def test_upload_validation_uses_the_real_file_type():
    upload = photo_rules.build_upload("C:\\fotos\\tela quebrada.jpeg", JPEG, "Entrada", "  Tela   trincada ", "true")
    assert upload.filename == "tela quebrada.jpg" and upload.caption == "Tela trincada" and upload.mime == "image/jpeg"
    assert photo_rules.build_upload("x.png", PNG, "Reparo", "", "false").visible_to_client is False
    with pytest.raises(ValidationError, match="JPG, PNG ou WEBP"):
        photo_rules.build_upload("virus.jpg", b"MZ\x90\x00 executavel", "Entrada", "", True)
    with pytest.raises(ValidationError, match="5 MB"):
        photo_rules.build_upload("grande.jpg", JPEG + b"0" * photo_rules.MAX_BYTES, "Entrada", "", True)
    with pytest.raises(ValidationError, match="Etapa"):
        photo_rules.build_upload("x.jpg", JPEG, "Outra", "", True)


async def test_photos_scope_visibility_and_limits(gw):
    tech = PhotoService(gw, CARLOS)
    shown = await tech.add(MARINA_ORDER, "antes.jpg", JPEG, "Entrada", "Antes do reparo", True)
    hidden = await tech.add(MARINA_ORDER, "interno.png", PNG, "Diagnóstico", "Placa por dentro", False)
    assert shown.url.startswith("data:image/jpeg;base64,") and shown.author == "Carlos Mendes"
    with pytest.raises(PermissionDeniedError, match="outro técnico"):
        await PhotoService(gw, FERNANDA).add(MARINA_ORDER, "x.jpg", JPEG, "Entrada", "", True)
    with pytest.raises(ValidationError, match="cancelada"):
        await PhotoService(gw, ADMIN).add("OS-2026-00121", "x.jpg", JPEG, "Entrada", "", True)
    # O cliente vê só as fotos visíveis, e só das próprias ordens.
    assert [p.id for p in await PhotoService(gw, MARINA).for_client(MARINA_ORDER)] == [shown.id]
    with pytest.raises(NotFoundError):
        await PhotoService(gw, CAMILA).for_client(MARINA_ORDER)
    with pytest.raises(PermissionDeniedError):
        await PhotoService(gw, MARINA).add(MARINA_ORDER, "x.jpg", JPEG, "Entrada", "", True)
    # Remover: quem enviou ou o administrador.
    with pytest.raises(PermissionDeniedError, match="Só quem enviou"):
        await PhotoService(gw, ATTENDANT).delete(MARINA_ORDER, hidden.id)
    await PhotoService(gw, ADMIN).delete(MARINA_ORDER, hidden.id)
    for _ in range(photo_rules.MAX_PHOTOS - 1):
        await tech.add(MARINA_ORDER, "x.jpg", JPEG, "Reparo", "", True)
    with pytest.raises(ValidationError, match="no máximo 10"):
        await tech.add(MARINA_ORDER, "x.jpg", JPEG, "Reparo", "", True)


# ----------------------------------------------------------------------
# Mensagens e notificações
# ----------------------------------------------------------------------
async def test_messages_go_both_ways_and_notify_the_other_side(gw):
    await MessageService(gw, MARINA).client_send(MARINA_ORDER, "  Vai ficar pronto até sexta?  ")
    reply = await MessageService(gw, CARLOS).send(MARINA_ORDER, "Sim, termino amanhã.")
    assert reply.from_client is False
    staff_view = await MessageService(gw, ATTENDANT).list(MARINA_ORDER)
    assert [m.text for m in staff_view] == ["Vai ficar pronto até sexta?", "Sim, termino amanhã."]
    assert [m.author for m in await MessageService(gw, MARINA).client_list(MARINA_ORDER)] == [
        "Marina Oliveira", "Carlos Mendes"]
    # Mensagem do cliente avisa o técnico da ordem e o balcão; a resposta avisa o cliente.
    for who in (CARLOS, ATTENDANT, ADMIN):
        assert any(n.kind == NotificationKind.MESSAGE for n in await NotificationService(gw, who).mine())
    marina = await NotificationService(gw, MARINA).mine()
    assert marina[0].link == f"/minha-conta/ordens/{MARINA_ORDER}" and not marina[0].read
    assert not any(n.kind == NotificationKind.MESSAGE for n in await NotificationService(gw, FERNANDA).mine())
    with pytest.raises(NotFoundError):
        await MessageService(gw, CAMILA).client_send(MARINA_ORDER, "oi")
    with pytest.raises(PermissionDeniedError):
        await MessageService(gw, FERNANDA).send(MARINA_ORDER, "oi")
    with pytest.raises(ValidationError, match="Escreva"):
        await MessageService(gw, MARINA).client_send(MARINA_ORDER, "   ")


async def test_status_changes_and_decisions_notify_the_right_people(gw):
    orders = OrderService(gw, CARLOS, clock=lambda: AT)
    await orders.change_status(MARINA_ORDER, OrderStatus.DONE.value)
    marina = NotificationService(gw, MARINA)
    first = (await marina.mine())[0]
    assert first.kind == NotificationKind.STATUS and "pronto para retirada" in first.text
    await marina.mark_read(first.id)
    assert (await marina.mine())[0].read
    # Decisão do cliente avisa o técnico da ordem e o balcão, nunca o próprio cliente.
    waiting = await gw.orders.get_by_code("OS-2026-00123")  # Aguardando aprovação, técnico Carlos
    approved = waiting.model_copy(update={"status": OrderStatus.REPAIR})
    [notice] = notification_rules.order_change(waiting, approved, gw.auth.users, actor_id="6", by_client=True)
    assert notice.kind == NotificationKind.DECISION and "aprovado" in notice.title
    assert set(notice.user_ids) == {"3", "1", "2"}
    # Cada um vê só os próprios avisos.
    assert all(n.user_id == "1" for n in await NotificationService(gw, ADMIN).mine())


async def test_client_request_notifies_the_desk_and_low_stock_too(gw):
    await PortalService(gw, MARINA, clock=lambda: AT).request_service(
        {"equipment_id": "1", "problem": "Não liga", "delivery_mode": "Levar à loja"})
    desk = await NotificationService(gw, ATTENDANT).mine()
    assert desk[0].kind == NotificationKind.REQUEST and desk[0].link.startswith("/admin/ordens/OS-2026-")
    assert not await NotificationService(gw, CARLOS).mine()
    # Uma peça usada numa ordem que deixa o estoque no mínimo avisa o balcão.
    await OrderService(gw, CARLOS, clock=lambda: AT).add_item(
        MARINA_ORDER, {"kind": "Peça", "part_id": "2", "description": "Fonte", "quantity": "1", "unit_price": "150"})
    stock = [n for n in await NotificationService(gw, ADMIN).mine() if n.kind == NotificationKind.STOCK]
    assert stock and "Fonte 65 W" in stock[0].title and "Restam 2" in stock[0].text


# ----------------------------------------------------------------------
# Fornecedores e compras
# ----------------------------------------------------------------------
def test_cnpj_rules():
    assert normalize_cnpj("11.222.333/0001-81") == "11222333000181"
    assert normalize_cnpj("") == ""
    for bad in ("11.222.333/0001-82", "11111111111111", "123"):
        with pytest.raises(ValueError):
            normalize_cnpj(bad)


async def test_purchase_flow_enters_stock_once(gw):
    service = PurchasingService(gw, ATTENDANT, clock=lambda: AT)
    supplier = await service.add_supplier({"name": "Loja do Chip", "cnpj": "", "email": "chip@x.test",
                                           "phone": "(11) 91234-5678", "lead_days": "5"})
    with pytest.raises(ValidationError, match="com este nome"):
        await service.add_supplier({"name": "loja do chip"})
    suggestions = {p.name: qty for p, qty in await service.suggestions()}
    assert suggestions["Teclado ABNT2 para notebook"] == 2 and "SSD 480 GB" not in suggestions
    order = await service.create(supplier.id, [{"part_id": "5", "quantity": "2", "unit_cost": "80,00"},
                                               {"part_id": "4", "quantity": "3", "unit_cost": "120"}], "Urgente")
    assert order.number == "PC-0001" and str(order.total) == "520.00" and order.items[0].part_name
    assert "Teclado ABNT2 para notebook" not in {p.name for p, _ in await service.suggestions()}
    received = await service.receive(order.id)
    assert received.status == PurchaseStatus.RECEIVED
    parts = {p.id: p.quantity for p in await gw.parts.list()}
    assert parts["5"] == 2 and parts["4"] == 4
    assert (await gw.parts.movements())[0].note == "Pedido de compra PC-0001"
    with pytest.raises(ValidationError, match="em aberto"):
        await service.receive(order.id)
    assert any(n.kind == NotificationKind.PURCHASE for n in await NotificationService(gw, ADMIN).mine())


async def test_purchase_rules_and_permissions(gw):
    service = PurchasingService(gw, ADMIN, clock=lambda: AT)
    with pytest.raises(ValidationError, match="pelo menos uma"):
        await service.create("1", [])
    with pytest.raises(ValidationError, match="duas vezes"):
        await service.create("1", [{"part_id": "1", "quantity": "1", "unit_cost": "10"}] * 2)
    with pytest.raises(ValidationError):
        await service.create("1", [{"part_id": "1", "quantity": "0", "unit_cost": "10"}])
    order = await service.create("1", [{"part_id": "1", "quantity": "1", "unit_cost": "10"}])
    with pytest.raises(ValidationError, match="motivo"):
        await service.cancel(order.id, " ")
    cancelled = await service.cancel(order.id, "Fornecedor sem estoque")
    assert cancelled.status == PurchaseStatus.CANCELLED and (await gw.parts.get("1")).quantity == 6
    with pytest.raises(PermissionDeniedError):
        await PurchasingService(gw, CARLOS).purchases()
    off = await service.set_supplier_active("2", False)
    with pytest.raises(ValidationError, match="ativo"):
        await service.create(off.id, [{"part_id": "1", "quantity": "1", "unit_cost": "10"}])
    with pytest.raises(ValueError, match="CNPJ"):
        SupplierCreate(name="X", cnpj="123")
    assert purchase_rules.suggested_quantity((await gw.parts.get("4"))) == 3


# ----------------------------------------------------------------------
# Adaptador Xano das fotos (servidor simulado)
# ----------------------------------------------------------------------
async def test_xano_photos_send_multipart_and_map_signed_urls():
    import httpx

    from assistencia_tech.config import Settings
    from assistencia_tech.data.request_context import use_backend_token
    from assistencia_tech.data.xano import XanoClient, build_xano_gateway
    from assistencia_tech.data.xano.limits import RequestPacer, ResponseCache

    seen = []
    row = {"id": 9, "os_servicos_id": 125, "etapa": "diagnostico", "legenda": "Placa", "autor": "Carlos (Técnico)",
           "autor_id": 3, "visivel_cliente": False, "url": "https://x.invalid/vault/assinado?token=abc",
           "created_at": 1765371600000}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, request.headers.get("content-type", ""), request.content,
                     dict(request.url.params)))
        if request.method == "POST":
            return httpx.Response(200, json=row)
        if request.method == "DELETE":
            return httpx.Response(200, json={"success": True})
        return httpx.Response(200, json=[row])

    http = XanoClient("https://exemplo.invalid", 5, transport=httpx.MockTransport(handler),
                      pacer=RequestPacer(10_000, 1), cache=ResponseCache(0))
    repo = build_xano_gateway(Settings(data_source="xano", xano_base_url="https://exemplo.invalid"),
                              client=http).photos
    upload = photo_rules.build_upload("placa.png", PNG, "Diagnóstico", "Placa", False)
    use_backend_token("jwt-tecnico")
    try:
        photo = await repo.add("OS-2026-00125", upload, "Carlos", "3")
        listed = await repo.client_list("1", "OS-2026-00125")
        await repo.delete("OS-2026-00125", "9")
    finally:
        use_backend_token(None)
    method, path, ctype, body, _ = seen[0]
    assert (method, path) == ("POST", "/api:" + path.split("/api:")[1].split("/")[0] + "/os_fotos")
    assert ctype.startswith("multipart/form-data; boundary=")
    assert b'name="arquivo"; filename="placa.png"' in body and b"Content-Type: image/png" in body
    assert b'name="etapa"\r\n\r\ndiagnostico' in body and b'name="visivel_cliente"\r\n\r\nfalse' in body
    assert photo.stage.value == "Diagnóstico" and photo.visible_to_client is False and photo.author_id == "3"
    assert seen[1][1].endswith("/portal/fotos") and seen[1][4] == {"os_servicos_id": "125"}
    assert listed[0].url.startswith("https://") and seen[2][:2] == ("DELETE", seen[2][1]) and seen[2][1].endswith(
        "/os_fotos/9")


async def test_xano_purchasing_maps_orders_and_sends_items():
    import httpx

    from assistencia_tech.config import Settings
    from assistencia_tech.data.request_context import use_backend_token
    from assistencia_tech.data.xano import XanoClient, build_xano_gateway
    from assistencia_tech.data.xano.limits import RequestPacer, ResponseCache

    calls = []
    order = {"id": 7, "fornecedor_id": 2, "fornecedor_nome": "Loja do Chip", "status": "recebido",
             "observacao": "", "autor": "Paulo (Atendente)", "created_at": 1765371600000,
             "recebido_em": 1765458000000, "motivo_cancelamento": None,
             "itens": [{"peca_id": 5, "peca_nome": "Teclado", "quantidade": 2, "custo_unitario": 80}]}

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path, request.content))
        return httpx.Response(200, json=order)

    http = XanoClient("https://exemplo.invalid", 5, transport=httpx.MockTransport(handler),
                      pacer=RequestPacer(10_000, 1), cache=ResponseCache(0))
    repo = build_xano_gateway(Settings(data_source="xano", xano_base_url="https://exemplo.invalid"),
                              client=http).purchasing
    draft = purchase_rules.build_purchase("2", [{"part_id": "5", "quantity": "2", "unit_cost": "80"}], "", "Paulo",
                                          AT)
    use_backend_token("jwt-atendente")
    try:
        created = await repo.create_purchase(draft)
        received = await repo.receive_purchase("7", "Paulo")
    finally:
        use_backend_token(None)
    import json as _json
    sent = _json.loads(calls[0][2])
    assert sent == {"fornecedor_id": 2, "observacao": "", "itens": [{"peca_id": 5, "quantidade": 2,
                                                                     "custo_unitario": 80.0}]}
    assert calls[1][1].endswith("/pedidos_compra/7/receber")
    assert created.number == "PC-0007" and received.status == PurchaseStatus.RECEIVED
    assert str(received.total) == "160.00" and received.items[0].part_name == "Teclado"
