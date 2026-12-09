"""Fotos, mensagens e notificações das ordens de serviço.

Mudanças add-order-photos, add-order-messages e add-notification-center.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import Field

from .entities import _Model


class PhotoStage(StrEnum):
    ENTRY = "Entrada"
    DIAGNOSIS = "Diagnóstico"
    REPAIR = "Reparo"
    DELIVERY = "Entrega"


PHOTO_STAGES: tuple[str, ...] = tuple(s.value for s in PhotoStage)


class OrderPhoto(_Model):
    """Foto do equipamento anexada à ordem. ``url`` é temporária (link assinado) ou ``data:``."""

    id: str
    order_code: str
    stage: PhotoStage
    caption: str = ""
    url: str
    author: str
    author_id: str = ""
    visible_to_client: bool = True
    at: datetime


class OrderMessage(_Model):
    """Mensagem trocada entre o cliente e a equipe dentro de uma ordem."""

    id: str
    order_code: str
    author: str
    author_id: str = ""
    from_client: bool
    text: str = Field(min_length=1)
    at: datetime


class NotificationKind(StrEnum):
    STATUS = "status"
    REQUEST = "solicitacao"
    DECISION = "decisao"
    MESSAGE = "mensagem"
    STOCK = "estoque"
    RATING = "avaliacao"
    PURCHASE = "compra"


class Notification(_Model):
    """Aviso dentro do sistema para um usuário (central de notificações)."""

    id: str
    user_id: str
    kind: NotificationKind
    title: str
    text: str = ""
    link: str = ""
    read: bool = False
    at: datetime
