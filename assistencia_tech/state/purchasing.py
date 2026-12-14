"""Página de compras: fornecedores, sugestão de reposição e pedidos (add-suppliers-purchasing)."""

from __future__ import annotations

from ..data.errors import DataAccessError, ValidationError
from ..domain import purchasing as rules
from ..domain.permissions import Permission
from ..domain.validators import format_brl, parse_brl
from ..presenters_collab import purchase_row, suggestion_row, supplier_row
from ..services import PurchasingService
from .base import AdminState


class PurchasingState(AdminState):
    suppliers: list[dict[str, str]] = []
    supplier_options: list[dict[str, str]] = []
    purchases: list[dict[str, str]] = []
    suggestions: list[dict[str, str]] = []
    purchase_parts: list[dict[str, str]] = []
    draft: list[dict[str, str]] = []
    draft_supplier: str = ""
    line_part: str = ""
    line_qty: str = "1"
    line_cost: str = ""
    supplier_form_key: int = 0
    note_key: int = 0
    cancel_open: bool = False
    cancel_id: str = ""
    cancel_number: str = ""

    async def load_purchasing(self):
        self._clear_feedback()
        redirect = await self._guard(Permission.STOCK_MANAGE)
        if redirect is not None:
            return redirect
        try:
            await self._reload()
        except DataAccessError as error:
            self.data_error = error.user_message

    async def _reload(self) -> None:
        service = PurchasingService(self._gateway(), await self._current())
        suppliers = await service.suppliers()
        self.suppliers = [supplier_row(s) for s in suppliers]
        self.supplier_options = [{"value": s.id, "label": s.name} for s in suppliers if s.active]
        self.purchases = [purchase_row(p) for p in await service.purchases()]
        self.suggestions = [suggestion_row(p, q) for p, q in await service.suggestions()]
        parts = [p for p in await self._gateway().parts.list() if p.active]
        self.purchase_parts = [{"value": p.id, "label": f"{p.code} — {p.name}"} for p in parts]
        self.data_error = ""

    async def _act(self, action, message: str):
        if not self._start():
            return
        try:
            await action(PurchasingService(self._gateway(), await self._current()))
            await self._reload()
            self.cancel_open = False
            yield self._succeed(message)
        except DataAccessError as error:
            yield self._fail(error)
        finally:
            self.is_loading = False

    # Fornecedores -------------------------------------------------------
    async def add_supplier(self, form_data: dict):
        async for event in self._act(lambda s: s.add_supplier(form_data), "Fornecedor cadastrado."):
            yield event
        if self.feedback_kind == "success":
            self.supplier_form_key += 1

    async def toggle_supplier(self, supplier_id: str, active: str):
        turn_on = active == ""
        async for event in self._act(lambda s: s.set_supplier_active(supplier_id, turn_on),
                                     "Fornecedor ativado." if turn_on else "Fornecedor desativado."):
            yield event

    # Rascunho do pedido ---------------------------------------------------
    def set_draft_supplier(self, value: str):
        self.draft_supplier = value

    def set_line_part(self, value: str):
        self.line_part = value

    def set_line_qty(self, value: str):
        self.line_qty = value

    def set_line_cost(self, value: str):
        self.line_cost = value

    def pick_suggestion(self, part_id: str, quantity: str):
        self.line_part, self.line_qty, self.line_cost = part_id, quantity, ""

    def add_line(self):
        self._clear_feedback()
        label = next((o["label"] for o in self.purchase_parts if o["value"] == self.line_part), "")
        try:
            if not label:
                raise ValidationError("Escolha a peça.")
            if any(line["part_id"] == self.line_part for line in self.draft):
                raise ValidationError("Esta peça já está no pedido.")
            if len(self.draft) >= rules.MAX_ITEMS:
                raise ValidationError(f"Um pedido pode ter no máximo {rules.MAX_ITEMS} peças.")
            qty = int(self.line_qty.strip() or "0")
            if not 1 <= qty <= 10000:
                raise ValidationError("A quantidade deve ser de 1 a 10.000.")
            cost = parse_brl(self.line_cost)
            if cost <= 0:
                raise ValidationError("Informe o custo unitário.")
        except ValueError:
            return self._fail(ValidationError("Quantidade ou custo inválido."))
        except ValidationError as error:
            return self._fail(error)
        self.draft = [*self.draft, {"part_id": self.line_part, "label": label, "quantity": str(qty),
                                    "unit_cost": str(cost), "cost_text": format_brl(cost),
                                    "subtotal": format_brl(cost * qty)}]
        self.line_part, self.line_qty, self.line_cost = "", "1", ""

    def remove_line(self, part_id: str):
        self.draft = [line for line in self.draft if line["part_id"] != part_id]

    async def create_purchase(self, form_data: dict):
        lines = [{"part_id": d["part_id"], "quantity": d["quantity"], "unit_cost": d["unit_cost"]} for d in self.draft]
        note = form_data.get("note", "")
        async for event in self._act(lambda s: s.create(self.draft_supplier, lines, note), "Pedido de compra aberto."):
            yield event
        if self.feedback_kind == "success":
            self.draft, self.draft_supplier = [], ""
            self.note_key += 1

    # Pedidos -------------------------------------------------------------
    async def receive(self, purchase_id: str):
        async for event in self._act(lambda s: s.receive(purchase_id),
                                     "Pedido recebido: as peças entraram no estoque."):
            yield event

    def open_cancel(self, purchase_id: str, number: str):
        self._clear_feedback()
        self.cancel_id, self.cancel_number, self.cancel_open = purchase_id, number, True

    def set_cancel_open(self, value: bool):
        self.cancel_open = value

    async def confirm_cancel(self, form_data: dict):
        async for event in self._act(lambda s: s.cancel(self.cancel_id, form_data.get("reason", "")),
                                     "Pedido cancelado."):
            yield event
