query "pedidos_compra" verb=GET {
  api_group = "atech_os"
  description = "Admin e atendente: pedidos de compra, do mais recente, com fornecedor e itens (add-suppliers-purchasing)."
  auth = "user"
  input {}
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente"]}
    } as $eu
    db.query "pedido_compra" {
      sort = {id: "desc"}
      return = {type: "list", paging: {page: 1, per_page: 50}}
    } as $pedidos
    var $saida {
      value = []
    }
    foreach ($pedidos) {
      each as $pedido {
        function.run "atech_pedido_completo" {
          input = {pedido_compra_id: $pedido.id}
        } as $completo
        var.update $saida {
          value = $saida|push:$completo
        }
      }
    }
  }
  response = $saida
  guid = "PDQygq57tp0HhLpl-qj2nrjeTWs"
}
