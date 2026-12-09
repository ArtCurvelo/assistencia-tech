"""Fornecedores e pedidos de compra de peças (mudança add-suppliers-purchasing)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..data.errors import ContractPendingError, ValidationError
from ..data.repositories import DataGateway
from ..domain import purchasing as rules
from ..domain.clock import Clock, now_brt
from ..domain.permissions import Permission, Principal, require
from ..models import Part
from ..models.purchasing import PurchaseOrder, PurchaseStatus, Supplier, SupplierCreate
from ..models.validation import parse_model

MAX_REASON = 200


class PurchasingService:
    def __init__(self, gateway: DataGateway, principal: Principal | None, *, clock: Clock = now_brt) -> None:
        self._gw = gateway
        self._principal = principal
        self._clock = clock

    @property
    def _repo(self):
        if self._gw.purchasing is None:
            raise ContractPendingError("Compras não estão disponíveis nesta fonte de dados.")
        return self._gw.purchasing

    def _user(self) -> Principal:
        return require(self._principal, Permission.STOCK_MANAGE)

    async def suppliers(self) -> list[Supplier]:
        self._user()
        return await self._repo.suppliers()

    async def add_supplier(self, form: Mapping[str, Any]) -> Supplier:
        self._user()
        return await self._repo.create_supplier(parse_model(SupplierCreate, form))

    async def set_supplier_active(self, supplier_id: str, active: bool) -> Supplier:
        self._user()
        supplier = next((s for s in await self._repo.suppliers() if s.id == supplier_id), None)
        if supplier is None:
            raise ValidationError("Fornecedor não encontrado.")
        return await self._repo.update_supplier(supplier.model_copy(update={"active": active}))

    async def purchases(self) -> list[PurchaseOrder]:
        self._user()
        return await self._repo.purchases()

    async def create(self, supplier_id: str, lines: list[Mapping[str, Any]], note: str = "") -> PurchaseOrder:
        user = self._user()
        order = rules.build_purchase(supplier_id, lines, note, user.name, self._clock())
        return await self._repo.create_purchase(order)

    async def receive(self, purchase_id: str) -> PurchaseOrder:
        user = self._user()
        return await self._repo.receive_purchase(purchase_id, user.name)

    async def cancel(self, purchase_id: str, reason: str) -> PurchaseOrder:
        user = self._user()
        text = " ".join(str(reason or "").split())
        if not text:
            raise ValidationError("Informe o motivo do cancelamento.")
        if len(text) > MAX_REASON:
            raise ValidationError(f"O motivo pode ter no máximo {MAX_REASON} caracteres.")
        return await self._repo.cancel_purchase(purchase_id, text, user.name)

    async def suggestions(self) -> list[tuple[Part, int]]:
        self._user()
        open_orders = [o for o in await self._repo.purchases() if o.status == PurchaseStatus.OPEN]
        return rules.reorder_suggestions(await self._gw.parts.list(), open_orders)
