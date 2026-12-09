"""Modo demonstração: fornecedores e pedidos de compra (mudança add-suppliers-purchasing)."""

from __future__ import annotations

from ...domain import purchasing as rules
from ...domain.clock import Clock, now_brt
from ...domain.notification_rules import Notice
from ...models.users import Role
from ...models import MovementKind
from ...models.collab import NotificationKind
from ...models.purchasing import PurchaseOrder, PurchaseStatus, Supplier, SupplierCreate
from ..errors import NotFoundError, ValidationError


def seed_suppliers() -> list[Supplier]:
    return [
        Supplier(id="1", name="Distribuidora Peças Rápidas (fictícia)", cnpj="11222333000181",
                 email="vendas@pecasrapidas.example.test", phone="(11) 3333-4444", lead_days=3),
        Supplier(id="2", name="Eletrônicos Centro Sul (fictícia)", cnpj="",
                 email="contato@centrosul.example.test", phone="(11) 98888-7777", lead_days=10),
    ]


class DemoPurchasingRepository:
    def __init__(self, suppliers: list[Supplier], parts, hub=None, *, clock: Clock = now_brt) -> None:
        self.supplier_items = list(suppliers)
        self.items: list[PurchaseOrder] = []
        self._parts = parts
        self._hub = hub
        self._clock = clock

    async def suppliers(self) -> list[Supplier]:
        return sorted(self.supplier_items, key=lambda s: s.name.casefold())

    def _check_unique(self, data: SupplierCreate, ignore_id: str = "") -> None:
        for s in self.supplier_items:
            if s.id == ignore_id:
                continue
            if data.cnpj and s.cnpj == data.cnpj:
                raise ValidationError("Já existe um fornecedor com este CNPJ.")
            if s.name.casefold() == data.name.casefold():
                raise ValidationError("Já existe um fornecedor com este nome.")

    async def create_supplier(self, data: SupplierCreate) -> Supplier:
        self._check_unique(data)
        supplier = Supplier(id=str(max((int(s.id) for s in self.supplier_items), default=0) + 1), **data.model_dump())
        self.supplier_items.append(supplier)
        return supplier

    async def update_supplier(self, supplier: Supplier) -> Supplier:
        if all(s.id != supplier.id for s in self.supplier_items):
            raise NotFoundError("Fornecedor não encontrado.")
        self._check_unique(supplier, supplier.id)
        self.supplier_items = [supplier if s.id == supplier.id else s for s in self.supplier_items]
        return supplier

    async def purchases(self) -> list[PurchaseOrder]:
        return sorted(self.items, key=lambda p: int(p.id), reverse=True)

    def _find(self, purchase_id: str) -> PurchaseOrder:
        for p in self.items:
            if p.id == purchase_id:
                return p
        raise NotFoundError("Pedido de compra não encontrado.")

    def _replace(self, order: PurchaseOrder) -> PurchaseOrder:
        self.items = [order if p.id == order.id else p for p in self.items]
        return order

    async def create_purchase(self, order: PurchaseOrder) -> PurchaseOrder:
        supplier = next((s for s in self.supplier_items if s.id == order.supplier_id), None)
        if supplier is None or not supplier.active:
            raise ValidationError("Escolha um fornecedor ativo.")
        parts = {p.id: p for p in self._parts.items}
        items = []
        for item in order.items:
            if item.part_id not in parts:
                raise ValidationError("Peça não encontrada no estoque.")
            items.append(item.model_copy(update={"part_name": parts[item.part_id].name}))
        created = order.model_copy(update={"id": str(len(self.items) + 1), "supplier_name": supplier.name,
                                           "items": tuple(items)})
        self.items.append(created)
        return created

    async def receive_purchase(self, purchase_id: str, author: str) -> PurchaseOrder:
        order = self._find(purchase_id)
        rules.ensure_open(order, "receber")
        snapshot = (list(self._parts.items), list(self._parts.history))
        try:  # tudo ou nada, como a transação do Xano
            for item in order.items:
                self._parts._move(item.part_id, MovementKind.IN, item.quantity, author, "",
                                  f"Pedido de compra {order.number}")
        except Exception:
            self._parts.items, self._parts.history = snapshot
            raise
        received = self._replace(order.model_copy(update={"status": PurchaseStatus.RECEIVED,
                                                          "received_at": self._clock()}))
        if self._hub is not None:
            admins = tuple(u.id for u in self._hub.users if u.active and u.role == Role.ADMIN)
            if admins:
                self._hub.emit(Notice(admins, NotificationKind.PURCHASE, f"Pedido {order.number} recebido",
                                      f"{author} deu entrada em {len(order.items)} item(ns) no estoque.",
                                      "/admin/compras"))
        return received

    async def cancel_purchase(self, purchase_id: str, reason: str, author: str) -> PurchaseOrder:
        order = self._find(purchase_id)
        rules.ensure_open(order, "cancelar")
        return self._replace(order.model_copy(update={"status": PurchaseStatus.CANCELLED,
                                                      "cancel_reason": reason}))
