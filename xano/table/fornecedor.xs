// Fornecedores de peças (add-suppliers-purchasing).
table "fornecedor" {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    text nome filters=trim
    text? cnpj? filters=trim
    text? email? filters=trim|lower
    text? telefone? filters=trim
    int prazo_dias?=7 filters=min:0
    bool ativo?=true
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree", field: [{name: "nome"}]}
  ]
  guid = "JsCDFIhZaKChuW72qEOHcVObWZc"
}
