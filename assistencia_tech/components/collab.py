"""Galeria de fotos e conversa da ordem (add-order-photos e add-order-messages)."""

from __future__ import annotations

import reflex as rx

from .ui import empty_state, field, panel, panel_header, small_button, submit_button

ACCEPT = {"image/jpeg": [".jpg", ".jpeg"], "image/png": [".png"], "image/webp": [".webp"]}
MAX_SIZE = 5 * 1024 * 1024


def _photo_card(row, on_delete=None) -> rx.Component:
    staff = on_delete is not None
    badges = [rx.text(row["stage"], class_name="pill")]
    if staff:
        badges.append(rx.text(row["visible"], class_name=row["visible_class"]))
    parts = [
        rx.link(rx.image(src=row["url"], alt="Foto do equipamento", class_name="photo-img", loading="lazy"),
                href=row["url"], is_external=True, title="Abrir em tamanho real"),
        rx.flex(*badges, gap="6px", wrap="wrap"),
        rx.cond(row["caption"] != "", rx.text(row["caption"], class_name="photo-caption")),
        rx.text(row["author"], " · ", row["at"], class_name="muted tiny"),
    ]
    if staff:
        parts.append(rx.cond(row["can_delete"] != "",
                             small_button("Remover", "danger", on_click=on_delete(row["id"]))))
    return rx.box(*parts, class_name="photo-card")


def photo_gallery(photos, empty: str, on_delete=None) -> rx.Component:
    return rx.cond(
        photos.length() > 0,
        rx.box(rx.foreach(photos, lambda row: _photo_card(row, on_delete)), class_name="photo-grid"),
        empty_state(empty),
    )


def photo_upload(state, upload_id: str) -> rx.Component:
    """Formulário de envio da equipe: arquivo, etapa, legenda e visibilidade."""
    selected = rx.selected_files(upload_id)
    return rx.box(
        rx.upload(
            rx.vstack(
                rx.text("📷 Arraste a foto aqui ou clique para escolher", class_name="upload-title"),
                rx.text("JPG, PNG ou WEBP de até 5 MB", class_name="muted tiny"),
                rx.foreach(selected, lambda name: rx.text("Selecionada: ", name, class_name="upload-file")),
                align="center", spacing="1",
            ),
            id=upload_id, accept=ACCEPT, max_files=1, max_size=MAX_SIZE, multiple=False,
            class_name="upload-zone",
        ),
        rx.grid(
            field("Etapa", rx.select(state.stages, value=state.photo_stage, on_change=state.set_photo_stage)),
            field("Legenda (opcional)", rx.input(value=state.photo_caption, on_change=state.set_photo_caption,
                                                 max_length=120, placeholder="Ex.: tela trincada no canto",
                                                 class_name="input")),
            columns=rx.breakpoints(initial="1", md="2"), spacing="3", width="100%",
        ),
        rx.flex(
            rx.checkbox("Mostrar ao cliente no portal", checked=state.photo_visible,
                        on_change=state.set_photo_visible),
            rx.spacer(),
            rx.button("Anexar foto", class_name="btn btn-primary", type="button", loading=state.is_loading,
                      disabled=state.is_loading | (selected.length() == 0),
                      on_click=state.upload_photo(rx.upload_files(upload_id=upload_id))),
            align="center", wrap="wrap", gap="12px",
        ),
        class_name="photo-upload",
    )


def _bubble(row) -> rx.Component:
    return rx.box(
        rx.text(row["author"], " · ", row["side"], class_name="chat-author"),
        rx.text(row["text"], class_name="chat-text"),
        rx.text(row["at"], class_name="muted tiny"),
        class_name=row["class"],
    )


def chat_panel(title: str, messages, on_submit, form_key, can_send, placeholder: str, hint: str) -> rx.Component:
    return panel(
        panel_header(title),
        rx.cond(messages.length() > 0,
                rx.box(rx.foreach(messages, _bubble), class_name="chat-list"),
                empty_state("Nenhuma mensagem ainda.")),
        rx.cond(
            can_send,
            rx.form(
                rx.text_area(name="text", placeholder=placeholder, max_length=1000, class_name="input chat-input",
                             required=True),
                rx.flex(rx.text(hint, class_name="muted tiny"), rx.spacer(), submit_button("Enviar"),
                        align="center", gap="12px", wrap="wrap"),
                key=form_key, on_submit=on_submit, reset_on_submit=True, class_name="stack-form",
            ),
        ),
    )


def photos_panel(title: str, *children) -> rx.Component:
    return panel(panel_header(title), *children)
