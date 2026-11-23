// Gera um código de confirmação de 6 dígitos, guarda só o hash (sha256 do código + id da conta),
// com validade de 15 minutos e tentativas zeradas, e envia o código por e-mail (add-email-verification).
// Retorna true quando o e-mail foi aceito pelo SendGrid.
function "atech_novo_codigo" {
  input {
    int user_id
  }
  stack {
    db.get "user" {
      field_name = "id"
      field_value = $input.user_id
    } as $conta
    precondition ($conta != null) {
      error_type = "notfound"
      error = "Conta não encontrada."
    }
    // O XanoScript não tem gerador numérico: os dígitos decimais de um SHA-256 são uniformes.
    security.create_uuid as $semente
    var $digitos {
      value = "/[^0-9]/"|regex_replace:"":($semente|sha256)
    }
    var $codigo {
      value = $digitos|substr:0:6
    }
    db.patch "user" {
      field_name = "id"
      field_value = $conta.id
      data = {
        codigo_hash: ($codigo ~ ":" ~ $conta.id)|sha256,
        codigo_expira: now|transform_timestamp:"+15 minutes",
        codigo_tentativas: 0,
        codigo_enviado_em: now
      }
    } as $atualizada
    function.run "atech_enviar_email" {
      input = {
        para: $conta.email,
        nome: $conta.name,
        assunto: "Assistência TECH — seu código de confirmação: " ~ $codigo,
        texto: "Olá, " ~ ($conta.name|split:" "|first) ~ "!\n\nSeu código de confirmação é: " ~ $codigo ~ "\n\nEle vale por 15 minutos. Se você não criou uma conta na Assistência TECH, ignore este e-mail.\n\nAssistência TECH"
      }
    } as $enviado
  }
  response = $enviado
}
