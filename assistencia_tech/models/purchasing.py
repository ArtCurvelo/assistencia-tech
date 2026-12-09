"""Fornecedores e pedidos de compra de peças (mudança add-suppliers-purchasing)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import ClassVar

from pydantic import Field, field_validator

from ..domain.validators import normalize_phone
from .entities import Money, Text, _EMAIL_RE, _Model


def normalize_cnpj(value: str) -> str:
    """Somente dígitos; vazio é aceito (fornecedor pessoa física ou sem CNPJ)."""
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    if not digits:
        return ""
    if len(digits) != 14 or len(set(digits)) == 1:
        raise ValueError("CNPJ inválido.")
    for size in (12, 13):
        weights = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if size == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        total = sum(int(d) * w for d, w in zip(digits[:size], weights))
        check = 0 if total % 11 < 2 else 11 - total % 11
        if int(digits[size]) != check:
            raise ValueError("CNPJ inválido.")
    return digits


def format_cnpj(digits: str) -> str:
    if len(digits) != 14:
        return digits
    return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:]}"


class SupplierCreate(_Model):
    field_labels: ClassVar[dict[str, str]] = {"name": "Nome", "cnpj": "CNPJ", "email": "E-mail",
                                              "phone": "Telefone", "lead_days": "Prazo de entrega"}

    name: Text = Field(max_length=120)
    cnpj: str = ""
    email: str = ""
    phone: str = ""
    lead_days: int = Field(default=7, ge=0, le=120)  # prazo usual de entrega, em dias
    active: bool = True

    @field_validator("cnpj", mode="before")
    @classmethod
    def _cnpj(cls, value: object) -> str:
        return normalize_cnpj(str(value or ""))

    @field_validator("email", mode="before")
    @classmethod
    def _email(cls, value: object) -> str:
        text = str(value or "").strip().lower()
        if text and not _EMAIL_RE.match(text):
            raise ValueError("E-mail inválido.")
        return text

    @field_validator("phone", mode="before")
    @classmethod
    def _phone(cls, value: object) -> str:
        text = str(value or "").strip()
        return normalize_phone(text) if text else ""


class Supplier(SupplierCreate):
    id: str


class PurchaseStatus(StrEnum):
    OPEN = "Aberto"
    RECEIVED = "Recebido"
    CANCELLED = "Cancelado"


class PurchaseItem(_Model):
    field_labels: ClassVar[dict[str, str]] = {"part_id": "Peça", "quantity": "Quantidade",
                                              "unit_cost": "Custo unitário"}

    part_id: Text
    part_name: str = ""
    quantity: int = Field(ge=1, le=10000)
    unit_cost: Money

    @property
    def subtotal(self) -> Decimal:
        return self.unit_cost * self.quantity


class PurchaseOrder(_Model):
    id: str = ""
    supplier_id: Text
    supplier_name: str = ""
    status: PurchaseStatus = PurchaseStatus.OPEN
    items: tuple[PurchaseItem, ...]
    note: str = ""
    author: str = ""
    created_at: datetime
    received_at: datetime | None = None
    cancel_reason: str = ""

    @property
    def total(self) -> Decimal:
        return sum((i.subtotal for i in self.items), Decimal("0"))

    @property
    def number(self) -> str:
        return f"PC-{int(self.id):04d}" if self.id.isdigit() else "PC-novo"
