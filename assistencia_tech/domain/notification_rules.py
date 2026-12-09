"""Quem recebe cada aviso da central de notificações (mudança add-notification-center).

Funções puras. O modo demonstração usa estas regras; o backend Xano aplica as
mesmas nos endpoints (função ``atech_notificar``).
"""

from __future__ import annotations

from dataclasses import dataclass

from ..models import OrderStatus, ServiceOrder
from ..models.collab import NotificationKind
from ..models.users import Role, UserAccount

MAX_LISTED = 30
STAFF_DESK = (Role.ADMIN, Role.ATTENDANT)

# O que o cliente lê quando a ordem chega a cada status.
STATUS_TEXT = {
    OrderStatus.RECEIVED: "Recebemos o seu equipamento.",
    OrderStatus.ANALYSIS: "O técnico começou a análise do seu equipamento.",
    OrderStatus.AWAITING_APPROVAL: "O orçamento está pronto: aprove ou recuse no portal.",
    OrderStatus.REPAIR: "O reparo do seu equipamento começou.",
    OrderStatus.DONE: "O reparo terminou: o equipamento está pronto para retirada.",
    OrderStatus.DELIVERED: "Equipamento entregue. Conte para nós como foi o atendimento.",
    OrderStatus.CANCELLED: "A ordem de serviço foi cancelada.",
}


@dataclass(frozen=True)
class Notice:
    user_ids: tuple[str, ...]
    kind: NotificationKind
    title: str
    text: str
    link: str


def client_link(code: str) -> str:
    return f"/minha-conta/ordens/{code}"


def staff_link(code: str) -> str:
    return f"/admin/ordens/{code}"


def _active(users: list[UserAccount]) -> list[UserAccount]:
    return [u for u in users if u.active]


def client_users(users: list[UserAccount], client_id: str) -> tuple[str, ...]:
    return tuple(u.id for u in _active(users) if u.role == Role.CLIENT and u.client_id == client_id)


def desk_users(users: list[UserAccount]) -> tuple[str, ...]:
    return tuple(u.id for u in _active(users) if u.role in STAFF_DESK)


def technician_users(users: list[UserAccount], technician_id: str | None) -> tuple[str, ...]:
    if not technician_id:
        return ()
    return tuple(u.id for u in _active(users) if u.role == Role.TECHNICIAN and u.technician_id == technician_id)


def _without(ids: tuple[str, ...], actor_id: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(i for i in ids if i != actor_id))


def order_change(before: ServiceOrder | None, after: ServiceOrder, users: list[UserAccount],
                 actor_id: str = "", by_client: bool = False) -> list[Notice]:
    """Avisos de uma gravação de ordem: solicitação, decisão do cliente, mudança de status e avaliação."""
    code, notices = after.code, []
    if before is None:
        if after.status == OrderStatus.REQUESTED:
            notices.append(Notice(desk_users(users), NotificationKind.REQUEST, f"Nova solicitação {code}",
                                  "Um cliente pediu atendimento pelo portal.", staff_link(code)))
        return [n for n in notices if n.user_ids]
    if before.status != after.status:
        if by_client:
            approved = after.status == OrderStatus.REPAIR
            ids = technician_users(users, after.technician_id) + desk_users(users)
            notices.append(Notice(ids, NotificationKind.DECISION,
                                  f"Orçamento {'aprovado' if approved else 'recusado'}: {code}",
                                  "O cliente aprovou o orçamento; o reparo pode começar." if approved
                                  else "O cliente recusou o orçamento.", staff_link(code)))
        elif after.status in STATUS_TEXT:
            notices.append(Notice(client_users(users, after.client_id), NotificationKind.STATUS,
                                  f"{code}: {after.status.value}", STATUS_TEXT[after.status], client_link(code)))
    if before.rating is None and after.rating is not None:
        admins = tuple(u.id for u in _active(users) if u.role == Role.ADMIN)
        notices.append(Notice(admins, NotificationKind.RATING, f"Nova avaliação: nota {after.rating.score}",
                              f"O cliente avaliou o atendimento da {code}.", staff_link(code)))
    return [Notice(_without(n.user_ids, actor_id), n.kind, n.title, n.text, n.link)
            for n in notices if _without(n.user_ids, actor_id)]


def new_message(order: ServiceOrder, users: list[UserAccount], from_client: bool, author: str,
                actor_id: str = "") -> Notice | None:
    """Mensagem do cliente avisa o técnico e o balcão; mensagem da equipe avisa o cliente."""
    if from_client:
        ids = technician_users(users, order.technician_id) + desk_users(users)
        link = staff_link(order.code)
    else:
        ids = client_users(users, order.client_id)
        link = client_link(order.code)
    ids = _without(ids, actor_id)
    if not ids:
        return None
    return Notice(ids, NotificationKind.MESSAGE, f"Nova mensagem na {order.code}", f"{author} escreveu.", link)


def low_stock(part_name: str, quantity: int, minimum: int, users: list[UserAccount]) -> Notice | None:
    """Uma saída deixou a peça no mínimo ou abaixo dele."""
    ids = desk_users(users)
    if not ids or quantity > minimum:
        return None
    text = "Esgotada." if quantity <= 0 else f"Restam {quantity} (mínimo {minimum})."
    return Notice(ids, NotificationKind.STOCK, f"Estoque baixo: {part_name}", text, "/admin/estoque")
