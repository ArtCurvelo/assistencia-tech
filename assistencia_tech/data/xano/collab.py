"""Mensagens e notificações no Xano (add-order-messages e add-notification-center).

Os avisos são criados pelo próprio backend, dentro dos endpoints que mudam a
ordem; aqui só se lê a central e se marcam os avisos como lidos.
"""

from __future__ import annotations

from typing import Any

from ...models.collab import Notification, NotificationKind, OrderMessage
from ..errors import UnexpectedError
from . import mappers
from .base import XanoRepository, numeric_id


def _order_id(code: str) -> int:
    return numeric_id(str(mappers.parse_order_code(code)[1]), "Ordem de serviço")


def message_from(record: dict[str, Any], order_code: str) -> OrderMessage:
    return OrderMessage(
        id=mappers._id(record.get("id")),
        order_code=order_code,
        author=mappers._text(record.get("autor_nome")) or "Usuário",
        author_id=mappers._id(record.get("autor_id")) if record.get("autor_id") else "",
        from_client=bool(record.get("do_cliente")),
        text=mappers._text(record.get("texto")) or "(mensagem vazia)",
        at=mappers._required_datetime(record.get("created_at")),
    )


def notification_from(record: dict[str, Any]) -> Notification:
    try:
        kind = NotificationKind(mappers._text(record.get("tipo")))
    except ValueError as exc:
        raise UnexpectedError(detail=f"tipo de notificação desconhecido: {record.get('tipo')!r}") from exc
    return Notification(
        id=mappers._id(record.get("id")),
        user_id=mappers._id(record.get("user_id")),
        kind=kind,
        title=mappers._text(record.get("titulo")) or "Aviso",
        text=mappers._text(record.get("texto")),
        link=mappers._text(record.get("link")),
        read=bool(record.get("lida")),
        at=mappers._required_datetime(record.get("created_at")),
    )


class XanoMessageRepository(XanoRepository):
    async def list(self, order_code: str) -> list[OrderMessage]:
        rows = await self._list("messages.list", params={"os_servicos_id": _order_id(order_code)})
        return [message_from(r, order_code) for r in rows]

    async def add(self, order_code: str, text: str, author: str, author_id: str) -> OrderMessage:
        body = {"os_servicos_id": _order_id(order_code), "texto": text}
        return message_from(await self._record("messages.add", json=body), order_code)

    async def client_list(self, client_id: str, order_code: str) -> list[OrderMessage]:
        rows = await self._list("messages.client_list", params={"os_servicos_id": _order_id(order_code)})
        return [message_from(r, order_code) for r in rows]

    async def client_add(self, client_id: str, order_code: str, text: str, author: str,
                         author_id: str) -> OrderMessage:
        body = {"os_servicos_id": _order_id(order_code), "texto": text}
        return message_from(await self._record("messages.client_add", json=body), order_code)


class XanoNotificationRepository(XanoRepository):
    async def mine(self, user_id: str) -> list[Notification]:
        # O token define o usuário: o backend nunca aceita outro user_id.
        items = [notification_from(r) for r in await self._list("notifications.mine")]
        return sorted(items, key=lambda n: (n.at, int(n.id) if n.id.isdigit() else 0), reverse=True)

    async def mark_read(self, user_id: str, notification_id: str | None = None) -> None:
        body = {} if notification_id is None else {"notificacao_id": numeric_id(notification_id, "Notificação")}
        await self._call("notifications.read", json=body)
