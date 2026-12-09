// Pedido de compra com o nome do fornecedor e os itens (add-suppliers-purchasing).
function "atech_pedido_completo" {
  input {
    int pedido_compra_id
  }
  stack {
    db.get "pedido_compra" {
      field_name = "id"
      field_value = $input.pedido_compra_id
    } as $pedido
    db.get "fornecedor" {
      field_name = "id"
      field_value = $pedido.fornecedor_id
    } as $fornecedor
    db.query "pedido_compra_item" {
      where = $db.pedido_compra_item.pedido_compra_id == $pedido.id
      sort = {id: "asc"}
      return = {type: "list"}
    } as $itens
    var $com_nomes {
      value = []
    }
    foreach ($itens) {
      each as $item {
        db.get "peca" {
          field_name = "id"
          field_value = $item.peca_id
        } as $peca
        var.update $com_nomes {
          value = $com_nomes|push:($item|set:"peca_nome":$peca.nome)
        }
      }
    }
  }
  response = $pedido|set:"fornecedor_nome":$fornecedor.nome|set:"itens":$com_nomes
  guid = "qwPqahorghS5kP8Z-7T1NrK_kSo"
}
