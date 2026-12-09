"""Modo demonstração: fotos, mensagens e notificações em memória.

Mudanças add-order-photos, add-order-messages e add-notification-center. Como
no Xano, os avisos nascem do "backend" (aqui, os repositórios em memória) e
seguem as regras de ``domain.notification_rules``.
"""

from __future__ import annotations

import base64
import itertools

from ...domain import notification_rules as rules
from ...domain.clock import Clock, now_brt
from ...domain.photos import PhotoUpload
from ...models import ServiceOrder
from ...models.collab import Notification, OrderMessage, OrderPhoto
from ..errors import NotFoundError, ValidationError
from .auth import DemoAuthProvider


class DemoNotificationRepository:
    def __init__(self, auth: DemoAuthProvider, *, clock: Clock = now_brt) -> None:
        self._auth = auth
        self._clock = clock
        self.items: list[Notification] = []
        self._ids = itertools.count(1)

    @property
    def users(self):
        return list(self._auth.users)

    def emit(self, notice: rules.Notice | None) -> None:
        if notice is None:
            return
        for user_id in notice.user_ids:
            self.items.append(Notification(id=str(next(self._ids)), user_id=user_id, kind=notice.kind,
                                           title=notice.title, text=notice.text, link=notice.link,
                                           at=self._clock()))

    def order_changed(self, before: ServiceOrder | None, after: ServiceOrder, by_client: bool = False) -> None:
        for notice in rules.order_change(before, after, self.users, by_client=by_client):
            self.emit(notice)

    async def mine(self, user_id: str) -> list[Notification]:
        own = [n for n in self.items if n.user_id == user_id]
        return sorted(own, key=lambda n: (n.at, int(n.id)), reverse=True)[: rules.MAX_LISTED]

    async def mark_read(self, user_id: str, notification_id: str | None = None) -> None:
        self.items = [
            n.model_copy(update={"read": True})
            if n.user_id == user_id and (notification_id is None or n.id == notification_id) else n
            for n in self.items
        ]


class _OrderScoped:
    """Base: confere a ordem e o dono antes de mexer nos registros dela."""

    def __init__(self, orders, *, clock: Clock = now_brt) -> None:
        self._orders = orders
        self._clock = clock
        self._ids = itertools.count(1)

    async def _order(self, code: str) -> ServiceOrder:
        return await self._orders.get_by_code(code)

    async def _client_order(self, client_id: str, code: str) -> ServiceOrder:
        order = await self._order(code)
        if order.client_id != client_id:
            raise NotFoundError("Ordem de serviço não encontrada.")
        return order


class DemoPhotoRepository(_OrderScoped):
    def __init__(self, orders, *, clock: Clock = now_brt) -> None:
        super().__init__(orders, clock=clock)
        self.items: list[OrderPhoto] = []

    async def list(self, order_code: str) -> list[OrderPhoto]:
        order = await self._order(order_code)
        return [p for p in self.items if p.order_code == order.code]

    async def add(self, order_code: str, upload: PhotoUpload, author: str, author_id: str) -> OrderPhoto:
        order = await self._order(order_code)
        url = f"data:{upload.mime};base64,{base64.b64encode(upload.content).decode('ascii')}"
        photo = OrderPhoto(id=str(next(self._ids)), order_code=order.code, stage=upload.stage, caption=upload.caption,
                           url=url, author=author, author_id=author_id, visible_to_client=upload.visible_to_client,
                           at=self._clock())
        self.items.append(photo)
        return photo

    async def delete(self, order_code: str, photo_id: str) -> None:
        order = await self._order(order_code)
        if not any(p.id == photo_id and p.order_code == order.code for p in self.items):
            raise NotFoundError("Foto não encontrada.")
        self.items = [p for p in self.items if p.id != photo_id]

    async def client_list(self, client_id: str, order_code: str) -> list[OrderPhoto]:
        order = await self._client_order(client_id, order_code)
        return [p for p in self.items if p.order_code == order.code and p.visible_to_client]


class DemoMessageRepository(_OrderScoped):
    def __init__(self, orders, hub: DemoNotificationRepository, *, clock: Clock = now_brt) -> None:
        super().__init__(orders, clock=clock)
        self._hub = hub
        self.items: list[OrderMessage] = []

    def _append(self, order: ServiceOrder, text: str, author: str, author_id: str, from_client: bool) -> OrderMessage:
        message = OrderMessage(id=str(next(self._ids)), order_code=order.code, author=author, author_id=author_id,
                               from_client=from_client, text=text, at=self._clock())
        self.items.append(message)
        self._hub.emit(rules.new_message(order, self._hub.users, from_client, author, author_id))
        return message

    async def list(self, order_code: str) -> list[OrderMessage]:
        order = await self._order(order_code)
        return [m for m in self.items if m.order_code == order.code]

    async def add(self, order_code: str, text: str, author: str, author_id: str) -> OrderMessage:
        return self._append(await self._order(order_code), text, author, author_id, from_client=False)

    async def client_list(self, client_id: str, order_code: str) -> list[OrderMessage]:
        order = await self._client_order(client_id, order_code)
        return [m for m in self.items if m.order_code == order.code]

    async def client_add(self, client_id: str, order_code: str, text: str, author: str,
                         author_id: str) -> OrderMessage:
        order = await self._client_order(client_id, order_code)
        if not text.strip():
            raise ValidationError("Escreva a mensagem.")
        return self._append(order, text, author, author_id, from_client=True)
