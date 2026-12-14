"""Página de compras: reposição, pedidos e fornecedores (add-suppliers-purchasing)."""

from __future__ import annotations

import reflex as rx

from ..components import (
    admin_shell,
    dialog_actions,
    field,
    form_dialog,
    options_select,
    panel,
    panel_header,
    small_button,
    submit_button,
    table,
    text_input,
)
from ..state.purchasing import PurchasingState as S


def _suggestion_row(row) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.text(row["code"], class_name="code-text")),
        rx.table.cell(row["name"]),
        rx.table.cell(rx.text(row["quantity"], class_name="qty-text")),
        rx.table.cell(row["minimum"]),
        rx.table.cell(rx.text(row["suggested"], class_name="qty-text")),
        rx.table.cell(small_button("Usar no pedido", on_click=S.pick_suggestion(row["part_id"], row["suggested"]))),
    )


def _draft_row(row) -> rx.Component:
    return rx.table.row(
        rx.table.cell(row["label"]),
        rx.table.cell(row["quantity"]),
        rx.table.cell(row["cost_text"]),
        rx.table.cell(row["subtotal"], class_name="money-cell"),
        rx.table.cell(small_button("Remover", "danger", on_click=S.remove_line(row["part_id"]))),
    )


def _purchase_row(row) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.text(row["number"], class_name="code-text")),
        rx.table.cell(row["supplier"]),
        rx.table.cell(rx.text(row["status"], class_name=row["status_class"])),
        rx.table.cell(rx.text(row["items"], class_name="tiny")),
        rx.table.cell(row["total"], class_name="money-cell"),
        rx.table.cell(rx.text(row["created"], rx.cond(row["received"] != "", rx.text("Recebido em ", row["received"],
                                                                                     class_name="muted tiny")))),
        rx.table.cell(rx.cond(row["note"] != "", rx.text(row["note"], class_name="muted tiny"), "—")),
        rx.table.cell(rx.cond(
            row["open"] != "",
            rx.flex(small_button("Receber", on_click=S.receive(row["id"])),
                    small_button("Cancelar", "danger", on_click=S.open_cancel(row["id"], row["number"])), gap="8px"),
            rx.text("—", class_name="muted"),
        )),
    )


def _supplier_row(row) -> rx.Component:
    return rx.table.row(
        rx.table.cell(row["name"]),
        rx.table.cell(row["cnpj"]),
        rx.table.cell(row["email"]),
        rx.table.cell(row["phone"]),
        rx.table.cell(row["lead"]),
        rx.table.cell(rx.text(row["status"], class_name=row["status_class"])),
        rx.table.cell(small_button(rx.cond(row["active"] != "", "Desativar", "Ativar"),
                                   on_click=S.toggle_supplier(row["id"], row["active"]))),
    )


def _new_purchase() -> rx.Component:
    return panel(
        panel_header("Novo pedido de compra"),
        rx.grid(
            field("Fornecedor", options_select("supplier", S.supplier_options, "Escolha o fornecedor",
                                               value=S.draft_supplier, on_change=S.set_draft_supplier)),
            columns="1", width="100%",
        ),
        rx.grid(
            field("Peça", options_select("part", S.purchase_parts, "Escolha a peça",
                                         value=S.line_part, on_change=S.set_line_part)),
            field("Quantidade", rx.input(value=S.line_qty, on_change=S.set_line_qty, class_name="input",
                                         input_mode="numeric")),
            field("Custo unitário (R$)", rx.input(value=S.line_cost, on_change=S.set_line_cost, class_name="input",
                                                  placeholder="Ex.: 80,00", input_mode="decimal")),
            rx.flex(rx.button("Adicionar peça", on_click=S.add_line, type="button", class_name="btn btn-outline"),
                    align="end"),
            columns=rx.breakpoints(initial="1", md="2", xl="4"), spacing="3", width="100%",
        ),
        table(["Peça", "Qtd.", "Custo unitário", "Subtotal", ""], S.draft, _draft_row,
              "Adicione as peças do pedido (ou use uma sugestão de reposição)."),
        rx.form(
            field("Observação (opcional)", text_input("note", "Ex.: entregar até sexta", max_length=300)),
            submit_button("Abrir pedido"),
            key=S.note_key, on_submit=S.create_purchase, class_name="stack-form",
        ),
    )


def _supplier_form() -> rx.Component:
    return rx.form(
        rx.grid(
            field("Nome", text_input("name", "Ex.: Distribuidora Centro", required=True, max_length=120)),
            field("CNPJ (opcional)", text_input("cnpj", "00.000.000/0000-00")),
            field("E-mail", text_input("email", "vendas@fornecedor.com")),
            field("Telefone", text_input("phone", "(11) 99999-9999")),
            field("Prazo de entrega (dias)", text_input("lead_days", "7", default_value="7")),
            columns=rx.breakpoints(initial="1", md="2", xl="5"), spacing="3", width="100%",
        ),
        submit_button("Cadastrar fornecedor"),
        key=S.supplier_form_key, on_submit=S.add_supplier, class_name="stack-form",
    )


def purchasing_page() -> rx.Component:
    return admin_shell(
        "Compras",
        "Reposição do estoque: sugestões, pedidos aos fornecedores e recebimento das peças.",
        panel(
            panel_header("Sugestão de reposição"),
            rx.text("Peças ativas no mínimo ou abaixo dele que ainda não estão num pedido aberto. "
                    "A quantidade sugerida leva a peça ao dobro do mínimo.", class_name="muted tiny"),
            table(["Código", "Peça", "Em estoque", "Mínimo", "Sugerido", ""], S.suggestions, _suggestion_row,
                  "Nenhuma peça precisa de reposição agora."),
        ),
        _new_purchase(),
        panel(
            panel_header("Pedidos de compra"),
            table(["Número", "Fornecedor", "Situação", "Itens", "Total", "Aberto em", "Observação", "Ações"],
                  S.purchases, _purchase_row, "Nenhum pedido de compra ainda."),
        ),
        panel(
            panel_header("Fornecedores"),
            _supplier_form(),
            table(["Nome", "CNPJ", "E-mail", "Telefone", "Prazo", "Situação", ""], S.suppliers, _supplier_row,
                  "Nenhum fornecedor cadastrado."),
        ),
        form_dialog(
            "Cancelar pedido de compra",
            "O estoque não muda. Informe o motivo; ele fica registrado no pedido.",
            S.cancel_open,
            S.set_cancel_open,
            rx.form(
                rx.text("Pedido: ", rx.text.strong(S.cancel_number)),
                field("Motivo", text_input("reason", "Ex.: fornecedor sem estoque", required=True, max_length=200)),
                dialog_actions("Cancelar pedido"),
                on_submit=S.confirm_cancel, class_name="stack-form",
            ),
        ),
    )
