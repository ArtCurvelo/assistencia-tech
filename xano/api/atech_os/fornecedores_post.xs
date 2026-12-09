query "fornecedores" verb=POST {
  api_group = "atech_os"
  description = "Admin e atendente: cadastra fornecedor; nome e CNPJ únicos (add-suppliers-purchasing)."
  auth = "user"
  input {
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
    precondition ($input.nome != "" && ($input.nome|strlen) <= 120) {
      error_type = "inputerror"
      error = "Informe o nome do fornecedor (até 120 caracteres)."
    }
    precondition ($input.cnpj == null || $input.cnpj == "" || ($input.cnpj|strlen) == 14) {
      error_type = "inputerror"
      error = "CNPJ inválido."
    }
    db.query "fornecedor" {
      where = $db.fornecedor.nome == $input.nome
      return = {type: "exists"}
    } as $nome_em_uso
    precondition (!$nome_em_uso) {
      error_type = "inputerror"
      error = "Já existe um fornecedor com este nome."
    }
    conditional {
      if ($input.cnpj != null && $input.cnpj != "") {
        db.query "fornecedor" {
          where = $db.fornecedor.cnpj == $input.cnpj
          return = {type: "exists"}
        } as $cnpj_em_uso
        precondition (!$cnpj_em_uso) {
          error_type = "inputerror"
          error = "Já existe um fornecedor com este CNPJ."
        }
      }
    }
    db.add "fornecedor" {
      data = {
        nome: $input.nome,
        cnpj: $input.cnpj,
        email: $input.email,
        telefone: $input.telefone,
        prazo_dias: $input.prazo_dias ?? 7,
        ativo: $input.ativo ?? true
      }
    } as $fornecedor
  }
  response = $fornecedor
  guid = "H_QQV6qU2YkIXLK3t1-v2Gzj5nE"
}
