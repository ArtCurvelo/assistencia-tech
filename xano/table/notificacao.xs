// Central de notificações: um aviso por destinatário (add-notification-center).
table "notificacao" {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int user_id {
      table = "user"
    }
    enum tipo {
      values = ["status", "solicitacao", "decisao", "mensagem", "estoque", "avaliacao", "compra"]
    }
    text titulo filters=trim
    text? texto? filters=trim
    text? link? filters=trim
    bool lida?=false
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "user_id"}]}
  ]
  guid = "lMd0KsqZaDN28_W8Oe_9pN64keU"
}
