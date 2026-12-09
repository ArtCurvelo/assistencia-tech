query "fornecedores" verb=GET {
  api_group = "atech_os"
  description = "Admin e atendente: fornecedores em ordem alfabética (add-suppliers-purchasing)."
  auth = "user"
  input {}
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente"]}
    } as $eu
    db.query "fornecedor" {
      sort = {nome: "asc"}
      return = {type: "list"}
    } as $fornecedores
  }
  response = $fornecedores
  guid = "CYnazFEIzAmaQY2EQlVFHL8E1Fc"
}
