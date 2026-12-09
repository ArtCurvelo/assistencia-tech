"""Fotos, mensagens e notificações das ordens.

Mudanças add-order-photos, add-order-messages e add-notification-center. A
autorização é conferida aqui e de novo no backend.
"""

from __future__ import annotations

from ..data.errors import ContractPendingError, NotFoundError, ValidationError
from ..data.repositories import DataGateway
from ..domain import photos as photo_rules
from ..domain.permissions import Permission, Principal, ensure_can_modify_order, require, require_principal
from ..models import OrderStatus, ServiceOrder
from ..models.collab import Notification, OrderMessage, OrderPhoto

MAX_MESSAGE = 1000


def _feature(repo, label: str):
    if repo is None:
        raise ContractPendingError(f"{label} não está disponível nesta fonte de dados.")
    return repo


def clean_message(text: object) -> str:
    value = "\n".join(line.rstrip() for line in str(text or "").strip().splitlines()).strip()
    if not value:
        raise ValidationError("Escreva a mensagem.")
    if len(value) > MAX_MESSAGE:
        raise ValidationError(f"A mensagem pode ter no máximo {MAX_MESSAGE} caracteres.")
    return value


class _OrderFeature:
    def __init__(self, gateway: DataGateway, principal: Principal | None) -> None:
        self._gw = gateway
        self._principal = principal

    async def _staff_order(self, code: str) -> tuple[Principal, ServiceOrder]:
        user = require(self._principal, Permission.ORDERS_VIEW)
        return user, await self._gw.orders.get_by_code(code)

    def _client(self) -> tuple[Principal, str]:
        user = require(self._principal, Permission.PORTAL_VIEW)
        if not user.client_id:
            raise NotFoundError("Conta sem cliente associado.")
        return user, user.client_id


class PhotoService(_OrderFeature):
    @property
    def _repo(self):
        return _feature(self._gw.photos, "O envio de fotos")

    async def list(self, code: str) -> list[OrderPhoto]:
        _, order = await self._staff_order(code)
        return await self._repo.list(order.code)

    async def add(self, code: str, filename: str, content: bytes, stage: object, caption: object,
                  visible: object) -> OrderPhoto:
        user, order = await self._staff_order(code)
        upload = photo_rules.build_upload(filename, content, stage, caption, visible)
        photo_rules.ensure_can_add(user, order, await self._repo.list(order.code))
        return await self._repo.add(order.code, upload, user.name, user.user_id)

    async def delete(self, code: str, photo_id: str) -> None:
        user, order = await self._staff_order(code)
        photo = next((p for p in await self._repo.list(order.code) if p.id == photo_id), None)
        if photo is None:
            raise NotFoundError("Foto não encontrada.")
        photo_rules.ensure_can_delete(user, photo)
        await self._repo.delete(order.code, photo_id)

    async def for_client(self, code: str) -> list[OrderPhoto]:
        _, client_id = self._client()
        return photo_rules.for_client(await self._repo.client_list(client_id, code))


class MessageService(_OrderFeature):
    @property
    def _repo(self):
        return _feature(self._gw.messages, "A troca de mensagens")

    async def list(self, code: str) -> list[OrderMessage]:
        _, order = await self._staff_order(code)
        return sorted(await self._repo.list(order.code), key=lambda m: m.at)

    async def send(self, code: str, text: object) -> OrderMessage:
        user, order = await self._staff_order(code)
        ensure_can_modify_order(user, order)  # o técnico conversa só nas ordens dele
        return await self._repo.add(order.code, clean_message(text), user.name, user.user_id)

    async def client_list(self, code: str) -> list[OrderMessage]:
        _, client_id = self._client()
        return sorted(await self._repo.client_list(client_id, code), key=lambda m: m.at)

    async def client_send(self, code: str, text: object, order_status: OrderStatus | None = None) -> OrderMessage:
        user, client_id = self._client()
        if order_status == OrderStatus.CANCELLED:
            raise ValidationError("Esta ordem foi cancelada; fale com a assistência pelo telefone.")
        return await self._repo.client_add(client_id, code, clean_message(text), user.name, user.user_id)


class NotificationService:
    def __init__(self, gateway: DataGateway, principal: Principal | None) -> None:
        self._gw = gateway
        self._principal = principal

    async def mine(self) -> list[Notification]:
        user = require_principal(self._principal)
        if self._gw.notifications is None:
            return []
        return await self._gw.notifications.mine(user.user_id)

    async def mark_read(self, notification_id: str | None = None) -> None:
        user = require_principal(self._principal)
        if self._gw.notifications is not None:
            await self._gw.notifications.mark_read(user.user_id, notification_id)
