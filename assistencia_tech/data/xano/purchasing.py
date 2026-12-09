"""Fornecedores e pedidos de compra no Xano (mudança add-suppliers-purchasing).

O recebimento acontece no backend, numa transação que dá entrada de cada item
no estoque (``atech_mover_estoque``).
"""

from __future__ import annotations

from typing import Any

from ...models.purchasing import PurchaseItem, PurchaseOrder, PurchaseStatus, Supplier, SupplierCreate
from ..errors import UnexpectedError
from . import mappers
from .base import XanoRepository, numeric_id

STATUS_FROM_XANO = {"aberto": PurchaseStatus.OPEN, "recebido": PurchaseStatus.RECEIVED,
                    "cancelado": PurchaseStatus.CANCELLED}


def supplier_from(record: dict[str, Any]) -> Supplier:
    # Supplier.model_construct: os dados já foram validados ao gravar; o CNPJ antigo não deve derrubar a lista.
    return Supplier.model_construct(
        id=mappers._id(record.get("id")),
        name=mappers._text(record.get("nome")),
        cnpj=mappers._text(record.get("cnpj")),
        email=mappers._text(record.get("email")),
        phone=mappers._text(record.get("telefone")),
        lead_days=int(record.get("prazo_dias") or 0),
        active=record.get("ativo") is not False,
    )


def supplier_payload(data: SupplierCreate) -> dict[str, Any]:
    return {"nome": data.name, "cnpj": data.cnpj, "email": data.email, "telefone": data.phone,
            "prazo_dias": data.lead_days, "ativo": data.active}


def purchase_from(record: dict[str, Any]) -> PurchaseOrder:
    status = STATUS_FROM_XANO.get(mappers._text(record.get("status")))
    if status is None:
        raise UnexpectedError(detail=f"status de pedido desconhecido: {record.get('status')!r}")
    items = tuple(
        PurchaseItem(part_id=mappers._id(i.get("peca_id")), part_name=mappers._text(i.get("peca_nome")),
                     quantity=int(i.get("quantidade") or 0), unit_cost=mappers.to_money(i.get("custo_unitario")))
        for i in record.get("itens") or [] if isinstance(i, dict)
    )
    received = record.get("recebido_em")
    return PurchaseOrder(
        id=mappers._id(record.get("id")),
        supplier_id=mappers._id(record.get("fornecedor_id")),
        supplier_name=mappers._text(record.get("fornecedor_nome")),
        status=status,
        items=items,
        note=mappers._text(record.get("observacao")),
        author=mappers._text(record.get("autor")),
        created_at=mappers._required_datetime(record.get("created_at")),
        received_at=mappers.to_datetime(received) if received else None,
        cancel_reason=mappers._text(record.get("motivo_cancelamento")),
    )


class XanoPurchasingRepository(XanoRepository):
    async def suppliers(self) -> list[Supplier]:
        return [supplier_from(r) for r in await self._list("purchasing.suppliers")]

    async def create_supplier(self, data: SupplierCreate) -> Supplier:
        return supplier_from(await self._record("purchasing.supplier_create", json=supplier_payload(data)))

    async def update_supplier(self, supplier: Supplier) -> Supplier:
        sid = numeric_id(supplier.id, "Fornecedor")
        return supplier_from(await self._record("purchasing.supplier_update", path_params={"fornecedor_id": sid},
                                                json=supplier_payload(supplier)))

    async def purchases(self) -> list[PurchaseOrder]:
        return [purchase_from(r) for r in await self._list("purchasing.list")]

    async def create_purchase(self, order: PurchaseOrder) -> PurchaseOrder:
        body = {
            "fornecedor_id": numeric_id(order.supplier_id, "Fornecedor"),
            "observacao": order.note,
            "itens": [{"peca_id": numeric_id(i.part_id, "Peça"), "quantidade": i.quantity,
                       "custo_unitario": float(i.unit_cost)} for i in order.items],
        }
        return purchase_from(await self._record("purchasing.create", json=body))

    async def receive_purchase(self, purchase_id: str, author: str) -> PurchaseOrder:
        pid = numeric_id(purchase_id, "Pedido de compra")
        return purchase_from(await self._record("purchasing.receive", path_params={"pedido_compra_id": pid}))

    async def cancel_purchase(self, purchase_id: str, reason: str, author: str) -> PurchaseOrder:
        pid = numeric_id(purchase_id, "Pedido de compra")
        return purchase_from(await self._record("purchasing.cancel", path_params={"pedido_compra_id": pid},
                                                json={"motivo": reason}))
