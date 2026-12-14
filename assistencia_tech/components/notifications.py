"""Sino da central de notificações (mudança add-notification-center)."""

from __future__ import annotations

import reflex as rx

from ..state.notifications import NotificationState as N


def _item(row) -> rx.Component:
    return rx.box(
        rx.text(row["icon"], class_name="notif-icon"),
        rx.box(
            rx.text(row["title"], class_name="notif-title"),
            rx.cond(row["text"] != "", rx.text(row["text"], class_name="notif-text")),
            rx.text(row["at"], class_name="muted tiny"),
        ),
        class_name=row["class"],
        role="button",
        tab_index=0,
        on_click=N.open_notification(row["id"], row["link"]),
    )


def notification_bell() -> rx.Component:
    return rx.popover.root(
        rx.popover.trigger(
            rx.el.button(
                rx.text("🔔", class_name="bell-icon"),
                rx.cond(N.unread > 0,
                        rx.text(rx.cond(N.unread > 9, "9+", N.unread.to_string()), class_name="bell-badge")),
                class_name="bell-btn",
                type="button",
                aria_label=rx.cond(N.unread > 0, "Notificações: " + N.unread.to_string()
                                   + rx.cond(N.unread == 1, " não lida", " não lidas"),
                                   "Notificações"),
            ),
        ),
        rx.popover.content(
            rx.flex(
                rx.text("Notificações", class_name="notif-heading"),
                rx.spacer(),
                rx.cond(N.unread > 0, rx.button("Marcar todas como lidas", on_click=N.mark_all_read,
                                                class_name="btn-sm btn-sm-ghost", type="button")),
                align="center", gap="8px",
            ),
            rx.cond(
                N.notifications.length() > 0,
                rx.box(rx.foreach(N.notifications, _item), class_name="notif-list"),
                rx.text("Nenhuma notificação por enquanto.", class_name="muted notif-empty"),
            ),
            class_name="notif-popover",
            align="end",
        ),
        open=N.bell_open,
        on_open_change=N.set_bell_open,
    )


def bell_slot() -> rx.Component:
    """Sino que se carrega sozinho ao aparecer na página."""
    return rx.box(notification_bell(), on_mount=N.load_notifications, class_name="bell-slot")
