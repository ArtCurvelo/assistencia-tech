"""Central de notificações: o sino do cabeçalho (mudança add-notification-center).

Carrega ao montar o cabeçalho (a cada página) e ao abrir o sino; não há
consulta periódica, para respeitar o limite de requisições do Xano.
"""

from __future__ import annotations

import reflex as rx

from ..data.errors import DataAccessError
from ..presenters_collab import notification_rows
from ..services import NotificationService
from .base import AppState


class NotificationState(AppState):
    notifications: list[dict[str, str]] = []
    unread: int = 0
    bell_open: bool = False

    async def _refresh(self) -> None:
        principal = await self._current()
        if principal is None:
            self.notifications, self.unread = [], 0
            return
        items = await NotificationService(self._gateway(), principal).mine()
        self.notifications = notification_rows(items)
        self.unread = sum(1 for n in items if not n.read)

    async def load_notifications(self):
        try:
            await self._refresh()
        except DataAccessError:
            # O sino é complementar: uma falha não atrapalha a página.
            self.notifications, self.unread = [], 0

    async def set_bell_open(self, value: bool):
        self.bell_open = value
        if value:
            await self.load_notifications()

    async def open_notification(self, notification_id: str, link: str):
        self.bell_open = False
        try:
            await NotificationService(self._gateway(), await self._current()).mark_read(notification_id)
            await self._refresh()
        except DataAccessError:
            pass
        if link and link != "#":
            return rx.redirect(link)

    async def mark_all_read(self):
        try:
            await NotificationService(self._gateway(), await self._current()).mark_read(None)
            await self._refresh()
        except DataAccessError as error:
            return self._fail(error)
