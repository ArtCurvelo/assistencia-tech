// Pedidos de compra de peças; o recebimento dá entrada no estoque (add-suppliers-purchasing).
table "pedido_compra" {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int fornecedor_id {
      table = "fornecedor"
    }
    enum status?="aberto" {
      values = ["aberto", "recebido", "cancelado"]
    }
    text? observacao? filters=trim
    text autor filters=trim
    timestamp? recebido_em?
    text? motivo_cancelamento? filters=trim
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "status"}]}
  ]
  guid = "l2QxYil7xwZ4T6Oth-aXYMlMmJ4"
}
