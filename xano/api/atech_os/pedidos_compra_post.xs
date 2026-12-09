query "pedidos_compra" verb=POST {
  api_group = "atech_os"
  description = "Admin e atendente: abre um pedido de compra com 1 a 20 peças distintas de um fornecedor ativo (add-suppliers-purchasing)."
  auth = "user"
  input {
    int fornecedor_id
    text? observacao? filters=trim
    json itens
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente"]}
    } as $eu
    db.get "fornecedor" {
      field_name = "id"
      field_value = $input.fornecedor_id
    } as $fornecedor
    precondition ($fornecedor != null && $fornecedor.ativo) {
      error_type = "inputerror"
      error = "Escolha um fornecedor ativo."
    }
    precondition (($input.itens|count) >= 1 && ($input.itens|count) <= 20) {
      error_type = "inputerror"
      error = "O pedido deve ter de 1 a 20 peças."
    }
    precondition (($input.itens|map:$$.peca_id|unique|count) == ($input.itens|count)) {
      error_type = "inputerror"
      error = "A mesma peça aparece duas vezes no pedido: junte as quantidades."
    }
    precondition ($input.observacao == null || ($input.observacao|strlen) <= 300) {
      error_type = "inputerror"
      error = "A observação pode ter no máximo 300 caracteres."
    }
    foreach ($input.itens) {
      each as $item {
        db.get "peca" {
          field_name = "id"
          field_value = $item.peca_id
        } as $peca
        precondition ($peca != null) {
          error_type = "inputerror"
          error = "Peça não encontrada no estoque."
        }
        precondition ($item.quantidade >= 1 && $item.quantidade <= 10000) {
          error_type = "inputerror"
          error = "A quantidade de cada peça deve ser de 1 a 10000."
        }
        precondition ($item.custo_unitario > 0) {
          error_type = "inputerror"
          error = "O custo unitário deve ser maior que zero."
        }
      }
    }
    function.run "atech_autor" {
      input = {user_id: $auth.id}
    } as $autor
    db.transaction {
      stack {
        db.add "pedido_compra" {
          data = {fornecedor_id: $fornecedor.id, status: "aberto", observacao: $input.observacao, autor: $autor}
        } as $pedido
        foreach ($input.itens) {
          each as $item {
            db.add "pedido_compra_item" {
              data = {
                pedido_compra_id: $pedido.id,
                peca_id: $item.peca_id,
                quantidade: $item.quantidade,
                custo_unitario: $item.custo_unitario
              }
            } as $novo_item
          }
        }
      }
    }
    function.run "atech_pedido_completo" {
      input = {pedido_compra_id: $pedido.id}
    } as $completo
  }
  response = $completo
  guid = "n7lcT1AZqJvWvn3ydYQB2kMNZAk"
}
