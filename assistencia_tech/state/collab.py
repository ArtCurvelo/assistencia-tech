"""Fotos e mensagens no detalhe da ordem, para a equipe e para o cliente.

Mudanças add-order-photos e add-order-messages. Os estados herdam dos estados
das páginas e carregam depois deles (segundo evento do ``on_load``).
"""

from __future__ import annotations

import asyncio

import reflex as rx

from ..data.errors import DataAccessError
from ..domain import photos as photo_rules
from ..models import OrderStatus
from ..models.collab import PHOTO_STAGES, PhotoStage
from ..presenters_collab import message_rows, photo_rows
from ..services import MessageService, PhotoService
from .order_detail import OrderDetailState
from .portal import PortalOrderState

UPLOAD_ID = "foto_ordem"


class OrderCollabState(OrderDetailState):
    photos: list[dict[str, str]] = []
    messages: list[dict[str, str]] = []
    photo_stage: str = PhotoStage.ENTRY.value
    photo_caption: str = ""
    photo_visible: bool = True
    message_key: int = 0
    collab_error: str = ""
    stages: list[str] = list(PHOTO_STAGES)
    max_photos: int = photo_rules.MAX_PHOTOS

    async def _reload(self) -> None:
        principal = await self._current()
        gw = self._gateway()
        photos, messages = await asyncio.gather(PhotoService(gw, principal).list(self.code),
                                                MessageService(gw, principal).list(self.code))
        self.photos = photo_rows(photos, principal)
        self.messages = message_rows(messages, viewer_is_client=False)

    async def load_collab(self):
        self.photos, self.messages, self.collab_error = [], [], ""
        if not self.found:
            return
        try:
            await self._reload()
        except DataAccessError as error:
            self.collab_error = error.user_message

    def set_photo_stage(self, value: str):
        self.photo_stage = value

    def set_photo_caption(self, value: str):
        self.photo_caption = value

    def set_photo_visible(self, value: bool):
        self.photo_visible = bool(value)

    async def upload_photo(self, files: list[rx.UploadFile]):
        if not files:
            yield rx.toast.error("Escolha uma foto para enviar.")
            return
        if not self._start():
            return
        try:
            file = files[0]
            content = await file.read()
            name = getattr(file, "name", None) or getattr(file, "filename", None) or "foto"
            await PhotoService(self._gateway(), await self._current()).add(
                self.code, str(name), content, self.photo_stage, self.photo_caption, self.photo_visible)
            await self._reload()
            self.photo_caption = ""
            yield rx.clear_selected_files(UPLOAD_ID)
            yield self._succeed("Foto anexada à ordem.")
        except DataAccessError as error:
            yield self._fail(error)
        finally:
            self.is_loading = False

    async def delete_photo(self, photo_id: str):
        if not self._start():
            return
        try:
            await PhotoService(self._gateway(), await self._current()).delete(self.code, photo_id)
            await self._reload()
            yield self._succeed("Foto removida.")
        except DataAccessError as error:
            yield self._fail(error)
        finally:
            self.is_loading = False

    async def send_message(self, form_data: dict):
        if not self._start():
            return
        try:
            await MessageService(self._gateway(), await self._current()).send(self.code, form_data.get("text", ""))
            await self._reload()
            self.message_key += 1
            yield self._succeed("Mensagem enviada ao cliente.")
        except DataAccessError as error:
            yield self._fail(error)
        finally:
            self.is_loading = False


class PortalCollabState(PortalOrderState):
    photos: list[dict[str, str]] = []
    messages: list[dict[str, str]] = []
    message_key: int = 0
    can_message: bool = False

    async def _reload(self) -> None:
        principal = await self._current()
        gw = self._gateway()
        code = self.order.get("code", "")
        photos, messages = await asyncio.gather(PhotoService(gw, principal).for_client(code),
                                                MessageService(gw, principal).client_list(code))
        self.photos = photo_rows(photos)
        self.messages = message_rows(messages, viewer_is_client=True)

    async def load_collab(self):
        self.photos, self.messages = [], []
        self.can_message = self.found and self.order.get("status") != OrderStatus.CANCELLED.value
        if not self.found:
            return
        try:
            await self._reload()
        except DataAccessError:
            # Fotos e mensagens são complementares: a ordem continua visível mesmo se falharem.
            self.photos, self.messages = [], []

    async def send_message(self, form_data: dict):
        if not self._start():
            return
        try:
            status = OrderStatus(self.order.get("status")) if self.order.get("status") else None
            await MessageService(self._gateway(), await self._current()).client_send(
                self.order.get("code", ""), form_data.get("text", ""), status)
            await self._reload()
            self.message_key += 1
            yield self._succeed("Mensagem enviada à assistência.")
        except DataAccessError as error:
            yield self._fail(error)
        finally:
            self.is_loading = False
