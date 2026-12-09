query "fornecedores/{fornecedor_id}" verb=PATCH {
  api_group = "atech_os"
  description = "Admin e atendente: edita, ativa ou desativa um fornecedor (add-suppliers-purchasing)."
  auth = "user"
  input {
    int fornecedor_id {
      table = "fornecedor"
    }
    text nome filters=trim
    text? cnpj? filters=trim
    text? email? filters=trim|lower
    text? telefone? filters=trim
    int? prazo_dias?
    bool? ativo?
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente"]}
    } as $eu
    db.get "fornecedor" {
      field_name = "id"
      field_value = $input.fornecedor_id
    } as $atual
    precondition ($atual != null) {
      error_type = "notfound"
      error = "Fornecedor não encontrado."
    }
    precondition ($input.nome != "" && ($input.nome|strlen) <= 120) {
      error_type = "inputerror"
      error = "Informe o nome do fornecedor (até 120 caracteres)."
    }
    precondition ($input.cnpj == null || $input.cnpj == "" || ($input.cnpj|strlen) == 14) {
      error_type = "inputerror"
      error = "CNPJ inválido."
    }
    db.query "fornecedor" {
      where = $db.fornecedor.nome == $input.nome && $db.fornecedor.id != $atual.id
      return = {type: "exists"}
    } as $nome_em_uso
    precondition (!$nome_em_uso) {
      error_type = "inputerror"
      error = "Já existe um fornecedor com este nome."
    }
    db.patch "fornecedor" {
      field_name = "id"
      field_value = $atual.id
      data = {
        nome: $input.nome,
        cnpj: $input.cnpj,
        email: $input.email,
        telefone: $input.telefone,
        prazo_dias: $input.prazo_dias ?? $atual.prazo_dias,
        ativo: $input.ativo ?? $atual.ativo
      }
    } as $fornecedor
  }
  response = $fornecedor
  guid = "XYvcD-MDB7Ts8KjcdQ8VaIvDFTw"
}
