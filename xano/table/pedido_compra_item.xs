// Itens do pedido de compra (add-suppliers-purchasing).
table "pedido_compra_item" {
  auth = false
  schema {
    int id
    int pedido_compra_id {
      table = "pedido_compra"
    }
    int peca_id {
      table = "peca"
    }
    int quantidade filters=min:1
    decimal custo_unitario filters=min:0.01
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "pedido_compra_id"}]}
  ]
  guid = "dkBYs8y9FmBE39B3FFis5w7dUZg"
}
