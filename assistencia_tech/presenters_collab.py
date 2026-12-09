"""Linhas de tela das fotos, mensagens e notificações (add-order-photos, add-order-messages, add-notification-center)."""

from __future__ import annotations

from .domain.clock import format_datetime
from .domain.permissions import Principal, Role
from .models.collab import Notification, OrderMessage, OrderPhoto

Row = dict[str, str]


def photo_rows(photos: list[OrderPhoto], principal: Principal | None = None) -> list[Row]:
    rows = []
    for p in photos:
        can_delete = principal is not None and (principal.role == Role.ADMIN or p.author_id == principal.user_id)
        rows.append({
            "id": p.id,
            "url": p.url,
            "stage": p.stage.value,
            "caption": p.caption,
            "author": p.author,
            "at": format_datetime(p.at),
            "visible": "Visível ao cliente" if p.visible_to_client else "Só a equipe",
            "visible_class": "pill pill-ok" if p.visible_to_client else "pill pill-muted",
            "can_delete": "1" if can_delete else "",
        })
    return rows


def message_rows(messages: list[OrderMessage], viewer_is_client: bool) -> list[Row]:
    rows = []
    for m in messages:
        mine = m.from_client == viewer_is_client
        rows.append({
            "id": m.id,
            "author": m.author,
            "side": "Cliente" if m.from_client else "Equipe",
            "text": m.text,
            "at": format_datetime(m.at),
            "class": "chat-bubble chat-mine" if mine else "chat-bubble chat-theirs",
        })
    return rows


KIND_ICONS = {"status": "🔄", "solicitacao": "📥", "decisao": "✅", "mensagem": "💬", "estoque": "📦",
              "avaliacao": "⭐", "compra": "🚚"}


def notification_rows(items: list[Notification]) -> list[Row]:
    return [{
        "id": n.id,
        "icon": KIND_ICONS.get(n.kind.value, "🔔"),
        "title": n.title,
        "text": n.text,
        "link": n.link or "#",
        "at": format_datetime(n.at),
        "class": "notif-item" if n.read else "notif-item notif-unread",
    } for n in items]


# ----------------------------------------------------------------------
# Compras (add-suppliers-purchasing)
# ----------------------------------------------------------------------
PURCHASE_CLASSES = {"Aberto": "pill", "Recebido": "pill pill-ok", "Cancelado": "pill pill-muted"}


def supplier_row(supplier) -> Row:
    from .models.purchasing import format_cnpj
    from .domain.validators import format_phone

    return {
        "id": supplier.id,
        "name": supplier.name,
        "cnpj": format_cnpj(supplier.cnpj) if supplier.cnpj else "—",
        "email": supplier.email or "—",
        "phone": format_phone(supplier.phone) if supplier.phone else "—",
        "lead": f"{supplier.lead_days} dia(s)",
        "status": "Ativo" if supplier.active else "Inativo",
        "status_class": "pill pill-ok" if supplier.active else "pill pill-muted",
        "active": "1" if supplier.active else "",
    }


def purchase_row(order) -> Row:
    from .domain.validators import format_brl

    items = "; ".join(f"{i.quantity}× {i.part_name or 'Peça ' + i.part_id}" for i in order.items)
    return {
        "id": order.id,
        "number": order.number,
        "supplier": order.supplier_name or "—",
        "status": order.status.value,
        "status_class": PURCHASE_CLASSES.get(order.status.value, "pill"),
        "items": items,
        "total": format_brl(order.total),
        "created": format_datetime(order.created_at),
        "received": format_datetime(order.received_at) if order.received_at else "",
        "author": order.author,
        "note": order.cancel_reason or order.note,
        "open": "1" if order.status.value == "Aberto" else "",
    }


def suggestion_row(part, quantity: int) -> Row:
    return {"part_id": part.id, "name": part.name, "code": part.code, "quantity": str(part.quantity),
            "minimum": str(part.min_quantity), "suggested": str(quantity)}
