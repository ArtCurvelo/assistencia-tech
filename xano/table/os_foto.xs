// Fotos do equipamento anexadas à ordem (add-order-photos). Arquivo no armazenamento privado.
table "os_foto" {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int os_servicos_id {
      table = "os_servicos"
    }
    enum etapa?="entrada" {
      values = ["entrada", "diagnostico", "reparo", "entrega"]
    }
    text? legenda? filters=trim
    image? foto?
    bool visivel_cliente?=true
    text autor filters=trim
    int? autor_id? {
      table = "user"
    }
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "os_servicos_id"}]}
  ]
  guid = "cS9oO3HAPJs1uBLx2NbvilP8kfA"
}
