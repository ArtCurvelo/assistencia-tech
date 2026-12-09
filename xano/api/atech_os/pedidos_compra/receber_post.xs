query "pedidos_compra/{pedido_compra_id}/receber" verb=POST {
  api_group = "atech_os"
  description = "Admin e atendente: recebe um pedido aberto e dá entrada de todos os itens no estoque, numa transação (add-suppliers-purchasing)."
  auth = "user"
  input {
    int pedido_compra_id {
      table = "pedido_compra"
    }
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
      error = "Só é possível receber um pedido em aberto."
    }
    db.query "pedido_compra_item" {
      where = $db.pedido_compra_item.pedido_compra_id == $pedido.id
      return = {type: "list"}
    } as $itens
    function.run "atech_autor" {
      input = {user_id: $auth.id}
    } as $autor
    var $numero {
      value = "PC-%04d"|sprintf:$pedido.id
    }
    db.transaction {
      stack {
        foreach ($itens) {
          each as $item {
            function.run "atech_mover_estoque" {
              input = {
                peca_id: $item.peca_id,
                tipo: "entrada",
                quantidade: $item.quantidade,
                autor: $autor,
                observacao: "Pedido de compra " ~ $numero
              }
            } as $peca
          }
        }
        db.patch "pedido_compra" {
          field_name = "id"
          field_value = $pedido.id
          data = {status: "recebido", recebido_em: now}
        } as $recebido
      }
    }
    function.run "atech_notificar" {
      input = {
        destino: "admin",
        exceto_id: $eu.id,
        tipo: "compra",
        titulo: "Pedido " ~ $numero ~ " recebido",
        texto: $autor ~ " deu entrada de " ~ ($itens|count) ~ " item(ns) no estoque.",
        link: "/admin/compras"
      }
    } as $avisos
    function.run "atech_pedido_completo" {
      input = {pedido_compra_id: $pedido.id}
    } as $completo
  }
  response = $completo
  guid = "syHnfAXUpw3gxgQzwcindjrP5Kg"
}
