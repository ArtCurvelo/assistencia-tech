// Mensagens entre o cliente e a equipe dentro da ordem (add-order-messages).
table "os_mensagem" {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int os_servicos_id {
      table = "os_servicos"
    }
    int autor_id {
      table = "user"
    }
    text autor_nome filters=trim
    bool do_cliente?=false
    text texto filters=trim
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "os_servicos_id"}]}
  ]
  guid = "5fNVXAnsSh5sVVqrJZfzfhO9vBc"
}
