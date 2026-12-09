"""Modo demonstração: repositórios em memória.

Os dados existem apenas enquanto o processo da aplicação estiver em execução
e são sempre identificados como demonstrativos na interface. Regras de
negócio não ficam aqui: estão em ``domain`` e ``services``.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import date

from ...config import DATA_SOURCE_DEMO
from ...models import (
    Client,
    ClientCreate,
    Equipment,
    EquipmentCreate,
    OrderStatus,
    PublicOrderView,
    PublicStats,
    ServiceOrder,
    Technician,
    serial_key,
)
from ...domain.passwords import verify_password
from ...domain.privacy import OPEN_ORDERS_MESSAGE
from ..errors import NotFoundError, PermissionDeniedError, ValidationError
from ..repositories import DataGateway
from . import seed
from ...domain import notification_rules
from ...domain.inventory import stock_effects
from .auth import DemoAuthProvider
from .collab import DemoMessageRepository, DemoNotificationRepository, DemoPhotoRepository
from .purchasing import DemoPurchasingRepository, seed_suppliers
from .inventory import DemoPartRepository, seed_parts
from .users import seed_users

YearProvider = Callable[[], int]
_CODE_RE = re.compile(r"^OS-(\d{4})-(\d+)$")


def format_order_code(year: int, number: int) -> str:
    return f"OS-{year}-{number:05d}"


def next_order_code(existing_codes: list[str], year: int) -> str:
    """Próximo código sequencial do ano, no formato ``OS-AAAA-NNNNN``."""
    numbers = [
        int(match.group(2))
        for code in existing_codes
        if (match := _CODE_RE.match(code.strip().upper())) and int(match.group(1)) == year
    ]
    return format_order_code(year, max(numbers, default=0) + 1)


def _next_id(ids: list[str]) -> str:
    return str(max((int(i) for i in ids if i.isdigit()), default=0) + 1)


class _MemoryRepository:
    entity_label = "Registro"

    def __init__(self, items: list) -> None:
        self.items = list(items)

    async def list(self) -> list:
        return list(self.items)

    async def get(self, item_id: str):
        for item in self.items:
            if item.id == item_id:
                return item
        raise NotFoundError(f"{self.entity_label} não encontrado.")

    async def update(self, entity):
        await self.get(entity.id)
        self.items = [entity if item.id == entity.id else item for item in self.items]
        return entity

    async def delete(self, item_id: str) -> None:
        await self.get(item_id)
        self.items = [item for item in self.items if item.id != item_id]


class DemoClientRepository(_MemoryRepository):
    entity_label = "Cliente"

    async def create(self, data: ClientCreate) -> Client:
        client = Client(id=_next_id([c.id for c in self.items]), **data.model_dump())
        self.items.append(client)
        return client


class DemoEquipmentRepository(_MemoryRepository):
    entity_label = "Equipamento"

    async def create(self, data: EquipmentCreate) -> Equipment:
        equipment = Equipment(id=_next_id([e.id for e in self.items]), **data.model_dump())
        self.items.append(equipment)
        return equipment


class DemoTechnicianRepository:
    def __init__(self, items: list[Technician]) -> None:
        self.items = list(items)

    async def list(self) -> list[Technician]:
        return list(self.items)

    async def create(self, name: str, specialty: str) -> Technician:
        technician = Technician(id=_next_id([t.id for t in self.items]), name=name, specialty=specialty)
        self.items.append(technician)
        return technician

    async def update(self, technician: Technician) -> Technician:
        if all(t.id != technician.id for t in self.items):
            raise NotFoundError("Técnico não encontrado.")
        self.items = [technician if t.id == technician.id else t for t in self.items]
        return technician


class DemoOrderRepository:
    def __init__(
        self, items: list[ServiceOrder], year_provider: YearProvider, stock: DemoPartRepository | None = None
    ) -> None:
        self.items = list(items)
        self._year = year_provider
        self._stock = stock
        self.hub = None  # central de notificações (add-notification-center)
        self.by_client = False  # gravação feita pelo próprio cliente (decisão do orçamento)

    def _apply_stock(self, before: ServiceOrder | None, after: ServiceOrder) -> None:
        # O estoque acompanha os itens das ordens, como um gatilho de banco (D2 de add-parts-inventory).
        if self._stock is not None:
            author = after.history[-1].author if after.history else "Sistema"
            levels = {p.id: p.quantity for p in self._stock.items}
            self._stock.apply(stock_effects(before, after), author, after.code)
            if self.hub is not None:
                for part in self._stock.items:
                    if part.quantity < levels.get(part.id, part.quantity):
                        self.hub.emit(notification_rules.low_stock(part.name, part.quantity, part.min_quantity,
                                                                   self.hub.users))

    def _notify(self, before: ServiceOrder | None, after: ServiceOrder) -> None:
        if self.hub is not None:
            self.hub.order_changed(before, after, by_client=self.by_client)

    async def list(self) -> list[ServiceOrder]:
        return sorted(self.items, key=lambda o: (o.opened_at, o.code), reverse=True)

    def _index_of(self, code: str) -> int:
        wanted = code.strip().upper()
        for index, order in enumerate(self.items):
            if order.code.upper() == wanted:
                return index
        raise NotFoundError(f"Ordem de serviço não encontrada: {code.strip() or '(vazio)'}.")

    async def get_by_code(self, code: str) -> ServiceOrder:
        return self.items[self._index_of(code)]

    async def next_code(self) -> str:
        return next_order_code([o.code for o in self.items], self._year())

    async def create(self, order: ServiceOrder) -> ServiceOrder:
        if any(o.code.upper() == order.code.upper() for o in self.items):
            raise ValidationError(f"Já existe uma ordem com o código {order.code}.")
        self._apply_stock(None, order)
        self.items.append(order)
        self._notify(None, order)
        return order

    async def save(self, order: ServiceOrder) -> ServiceOrder:
        index = self._index_of(order.code)
        before = self.items[index]
        self._apply_stock(before, order)
        self.items[index] = order
        self._notify(before, order)
        return order


class DemoPortalRepository:
    """Projeções do portal e da consulta pública sobre os repositórios em memória."""

    def __init__(
        self,
        clients: DemoClientRepository,
        equipment: DemoEquipmentRepository,
        orders: DemoOrderRepository,
        auth: DemoAuthProvider | None = None,
    ) -> None:
        self._clients = clients
        self._equipment = equipment
        self._orders = orders
        self._auth = auth

    async def _equipment_of(self, equipment_id: str) -> Equipment | None:
        try:
            return await self._equipment.get(equipment_id)
        except NotFoundError:
            return None

    async def client_account(self, client_id: str) -> Client:
        return await self._clients.get(client_id)

    async def client_orders(self, client_id: str) -> list[tuple[ServiceOrder, Equipment | None]]:
        orders = [o for o in await self._orders.list() if o.client_id == client_id]
        return [(o, await self._equipment_of(o.equipment_id)) for o in orders]

    async def save_client_decision(
        self, client_id: str, order: ServiceOrder, approve: bool, reason: str
    ) -> ServiceOrder:
        current = await self._orders.get_by_code(order.code)
        if current.client_id != client_id:
            raise NotFoundError("Ordem de serviço não encontrada.")
        self._orders.by_client = True
        try:
            return await self._orders.save(order)
        finally:
            self._orders.by_client = False

    async def save_rating(self, client_id: str, order: ServiceOrder) -> ServiceOrder:
        current = await self._orders.get_by_code(order.code)
        if current.client_id != client_id:
            raise NotFoundError("Ordem de serviço não encontrada.")
        if current.rating is not None:
            raise ValidationError("Esta ordem já foi avaliada.")
        return await self._orders.save(current.model_copy(update={"rating": order.rating}))

    async def client_equipment(self, client_id: str) -> list[Equipment]:
        return [e for e in await self._equipment.list() if e.client_id == client_id]

    async def add_client_equipment(self, client_id: str, data: EquipmentCreate) -> Equipment:
        key = serial_key(data.serial_number)
        if key and any(serial_key(e.serial_number) == key for e in await self._equipment.list()):
            raise ValidationError("Este número de série já está cadastrado.")
        return await self._equipment.create(data.model_copy(update={"client_id": client_id}))

    async def request_service(self, client_id: str, order: ServiceOrder) -> ServiceOrder:
        equipment = await self._equipment_of(order.equipment_id)
        if equipment is None or equipment.client_id != client_id or order.client_id != client_id:
            raise NotFoundError("Equipamento não encontrado.")
        return await self._orders.create(order)

    async def delete_account(self, user_id: str, client_id: str, password: str) -> None:
        """Mesmas regras do endpoint do Xano: senha, nada em andamento, anonimização e login desativado."""
        user = await self._auth.get_user(user_id)
        if not verify_password(password, user.password_hash):
            raise PermissionDeniedError("Senha incorreta.")
        orders = [o for o in await self._orders.list() if o.client_id == client_id]
        if any(o.status not in (OrderStatus.DELIVERED, OrderStatus.CANCELLED) for o in orders):
            raise ValidationError(OPEN_ORDERS_MESSAGE)
        await self._clients.update(Client.model_construct(id=client_id, name="Cliente anonimizado", cpf="", email="",
                                                          phone="", anonymized=True))
        self._auth.users = [
            u.model_copy(update={"name": "Cliente anonimizado", "email": f"anonimizado-u{u.id}@removido.invalid",
                                 "active": False}) if u.id == user_id else u
            for u in self._auth.users
        ]
        for order in orders:
            if order.rating and order.rating.comment:
                await self._orders.save(order.model_copy(update={"rating": order.rating.model_copy(
                    update={"comment": ""})}))

    async def public_stats(self) -> PublicStats:
        orders = await self._orders.list()
        scores = [o.rating.score for o in orders if o.rating is not None]
        finished = (OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REQUESTED)
        return PublicStats(
            delivered=sum(1 for o in orders if o.status == OrderStatus.DELIVERED),
            in_progress=sum(1 for o in orders if o.status not in finished),
            ratings=len(scores),
            promoters=sum(1 for s in scores if s >= 9),
            detractors=sum(1 for s in scores if s <= 6),
        )

    async def public_order(self, code: str) -> PublicOrderView:
        order = await self._orders.get_by_code(code)
        equipment = await self._equipment_of(order.equipment_id)
        return PublicOrderView(
            code=order.code,
            status=order.status,
            equipment=equipment.description if equipment else "Equipamento",
            updated_at=order.updated_at,
            due_date=order.due_date,
        )


def build_demo_gateway(year_provider: YearProvider | None = None) -> DataGateway:
    """Cria um gateway de demonstração com os dados fictícios iniciais."""
    clients = DemoClientRepository(seed.seed_clients())
    equipment = DemoEquipmentRepository(seed.seed_equipment())
    parts = DemoPartRepository(seed_parts())
    orders = DemoOrderRepository(seed.seed_orders(), year_provider or (lambda: date.today().year), parts)
    auth = DemoAuthProvider(seed_users())
    hub = DemoNotificationRepository(auth)
    orders.hub = hub
    return DataGateway(
        source=DATA_SOURCE_DEMO,
        label="Modo demonstração",
        is_demo=True,
        clients=clients,
        equipment=equipment,
        technicians=DemoTechnicianRepository(seed.seed_technicians()),
        orders=orders,
        auth=auth,
        portal=DemoPortalRepository(clients, equipment, orders, auth),
        parts=parts,
        photos=DemoPhotoRepository(orders),
        messages=DemoMessageRepository(orders, hub),
        notifications=hub,
        purchasing=DemoPurchasingRepository(seed_suppliers(), parts, hub),
    )
