"""Regras de fornecedores e pedidos de compra (mudança add-suppliers-purchasing)."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from ..data.errors import ValidationError
from ..models.inventory import Part
from ..models.purchasing import PurchaseItem, PurchaseOrder, PurchaseStatus
from ..models.validation import parse_model
from .inventory import stock_level

MAX_ITEMS = 20
MAX_NOTE = 300


def ensure_open(order: PurchaseOrder, action: str) -> None:
    if order.status != PurchaseStatus.OPEN:
        raise ValidationError(f"Só é possível {action} um pedido em aberto (este está {order.status.value}).")


def build_purchase(supplier_id: str, lines: list[Mapping[str, Any]], note: str, author: str,
                   now: datetime) -> PurchaseOrder:
    """Monta o pedido a partir das linhas do formulário (peça, quantidade, custo)."""
    if not str(supplier_id or "").strip():
        raise ValidationError("Escolha o fornecedor.")
    items = [parse_model(PurchaseItem, line) for line in lines if str(line.get("part_id", "")).strip()]
    if not items:
        raise ValidationError("Adicione pelo menos uma peça ao pedido.")
    if len(items) > MAX_ITEMS:
        raise ValidationError(f"Um pedido pode ter no máximo {MAX_ITEMS} peças.")
    if len({i.part_id for i in items}) != len(items):
        raise ValidationError("A mesma peça aparece duas vezes no pedido: junte as quantidades.")
    text = " ".join(str(note or "").split())
    if len(text) > MAX_NOTE:
        raise ValidationError(f"A observação pode ter no máximo {MAX_NOTE} caracteres.")
    return PurchaseOrder(supplier_id=str(supplier_id), items=tuple(items), note=text, author=author, created_at=now)


def suggested_quantity(part: Part) -> int:
    """Quanto pedir para a peça voltar ao dobro do mínimo (pelo menos 1)."""
    return max(1, 2 * max(part.min_quantity, 1) - part.quantity)


def reorder_suggestions(parts: list[Part], open_orders: list[PurchaseOrder]) -> list[tuple[Part, int]]:
    """Peças ativas com estoque baixo ou esgotado que ainda não estão num pedido em aberto."""
    pending = {i.part_id for o in open_orders if o.status == PurchaseStatus.OPEN for i in o.items}
    low = [p for p in parts if p.active and stock_level(p).value != "Normal" and p.id not in pending]
    return [(p, suggested_quantity(p)) for p in sorted(low, key=lambda p: (p.quantity, p.name.casefold()))]
