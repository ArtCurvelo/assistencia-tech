query "auth/confirmar_email" verb=POST {
  api_group = "atech_auth"
  description = "Público: confirma o e-mail com o código de 6 dígitos (validade de 15 minutos, até 5 tentativas) e devolve o token de acesso (add-email-verification)."
  input {
    email email filters=trim|lower
    text codigo filters=trim {
      sensitive = true
    }
  }
  stack {
    db.get "user" {
      field_name = "email"
      field_value = $input.email
    } as $conta
    precondition ($conta != null && $conta.email_verificado == false && $conta.codigo_hash != null) {
      error_type = "inputerror"
      error = "Não há confirmação pendente para este e-mail."
    }
    precondition ($conta.codigo_tentativas < 5) {
      error_type = "inputerror"
      error = "Muitas tentativas. Peça um novo código."
    }
    precondition ($conta.codigo_expira > now) {
      error_type = "inputerror"
      error = "O código expirou. Peça um novo código."
    }
    conditional {
      if ((($input.codigo ~ ":" ~ $conta.id)|sha256) != $conta.codigo_hash) {
        db.patch "user" {
          field_name = "id"
          field_value = $conta.id
          data = {codigo_tentativas: $conta.codigo_tentativas + 1}
        } as $errou
        precondition (false) {
          error_type = "inputerror"
          error = "Código incorreto."
        }
      }
    }
    db.patch "user" {
      field_name = "id"
      field_value = $conta.id
      data = {email_verificado: true, codigo_hash: null, codigo_expira: null, codigo_tentativas: 0}
    } as $confirmada
    security.create_auth_token {
      table = "user"
      id = $conta.id
      extras = {role: $conta.role}
      expiration = 86400
    } as $token
  }
  response = {authToken: $token, user_id: $conta.id}
}
