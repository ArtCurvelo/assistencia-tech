// Código da ordem no formato da aplicação: OS-AAAA-NNNNN.
function "atech_codigo_os" {
  input {
    int os_servicos_id
  }
  stack {
    db.get "os_servicos" {
      field_name = "id"
      field_value = $input.os_servicos_id
    } as $ordem
    var $codigo {
      value = "OS-%s-%05d"|sprintf:($ordem.created_at|format_timestamp:"Y":"America/Sao_Paulo"):$ordem.id
    }
  }
  response = $codigo
  guid = "UQPt-xTX9pGd0bQj0T3CqjW8J8Q"
}
