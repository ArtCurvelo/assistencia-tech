// Envia um e-mail de texto pelo SendGrid (add-email-verification).
// A chave e o remetente vêm de variáveis de ambiente do Xano; nunca do código.
// Retorna true quando o SendGrid aceita o envio (HTTP 202).
function "atech_enviar_email" {
  input {
    email para
    text nome
    text assunto
    text texto
  }
  stack {
    var $enviado {
      value = false
    }
    conditional {
      if ($env.SENDGRID_API_KEY != null && $env.SENDGRID_API_KEY != "" && $env.SENDGRID_FROM != null && $env.SENDGRID_FROM != "") {
        api.request {
          url = "https://api.sendgrid.com/v3/mail/send"
          method = "POST"
          params = {
            personalizations: [{to: [{email: $input.para, name: $input.nome}]}],
            from: {email: $env.SENDGRID_FROM, name: "Assistência TECH"},
            subject: $input.assunto,
            content: [{type: "text/plain", value: $input.texto}]
          }
          headers = ["Content-Type: application/json", "Authorization: Bearer " ~ $env.SENDGRID_API_KEY]
          timeout = 15
        } as $resposta
        var.update $enviado {
          value = $resposta.response.status == 202
        }
      }
    }
  }
  response = $enviado
}
