query "auth/reenviar_codigo" verb=POST {
  api_group = "atech_auth"
  description = "Público: envia um novo código de confirmação (no máximo um por minuto). A resposta é sempre a mesma, exista a conta ou não (add-email-verification)."
  input {
    email email filters=trim|lower
  }
  stack {
    db.get "user" {
      field_name = "email"
      field_value = $input.email
    } as $conta
    conditional {
      if ($conta != null && $conta.email_verificado == false && $conta.ativo) {
        precondition ($conta.codigo_enviado_em == null || ($conta.codigo_enviado_em|transform_timestamp:"+60 seconds") <= now) {
          error_type = "inputerror"
          error = "Aguarde um minuto para pedir outro código."
        }
        function.run "atech_novo_codigo" {
          input = {user_id: $conta.id}
        } as $enviado
      }
    }
  }
  response = {solicitado: true}
}
