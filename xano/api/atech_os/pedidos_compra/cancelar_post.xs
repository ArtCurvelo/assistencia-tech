query "pedidos_compra/{pedido_compra_id}/cancelar" verb=POST {
  api_group = "atech_os"
  description = "Admin e atendente: cancela um pedido aberto, com motivo; o estoque não muda (add-suppliers-purchasing)."
  auth = "user"
  input {
    int pedido_compra_id {
      table = "pedido_compra"
    }
    text motivo filters=trim
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente"]}
    } as $eu
    db.get "pedido_compra" {
      field_name = "id"
      field_value = $input.pedido_compra_id
    } as $pedido
    precondition ($pedido != null) {
      error_type = "notfound"
      error = "Pedido de compra não encontrado."
    }
    precondition ($pedido.status == "aberto") {
      error_type = "inputerror"
      error = "Só é possível cancelar um pedido em aberto."
    }
    precondition ($input.motivo != "" && ($input.motivo|strlen) <= 200) {
      error_type = "inputerror"
      error = "Informe o motivo do cancelamento (até 200 caracteres)."
    }
    db.patch "pedido_compra" {
      field_name = "id"
      field_value = $pedido.id
      data = {status: "cancelado", motivo_cancelamento: $input.motivo}
    } as $cancelado
    function.run "atech_pedido_completo" {
      input = {pedido_compra_id: $pedido.id}
    } as $completo
  }
  response = $completo
  guid = "AOW_Tjmoyn6bzj2gihfKL8FJJSw"
}
