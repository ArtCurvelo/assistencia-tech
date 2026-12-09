query "os_mensagens" verb=GET {
  api_group = "atech_os"
  description = "Colaboradores: mensagens de uma ordem, da mais antiga para a mais recente (add-order-messages)."
  auth = "user"
  input {
    int os_servicos_id
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente", "tecnico"]}
    } as $eu
    db.get "os_servicos" {
      field_name = "id"
      field_value = $input.os_servicos_id
    } as $ordem
    precondition ($ordem != null) {
      error_type = "notfound"
      error = "Ordem de serviço não encontrada."
    }
    db.query "os_mensagem" {
      where = $db.os_mensagem.os_servicos_id == $ordem.id
      sort = {id: "asc"}
      return = {type: "list"}
    } as $mensagens
  }
  response = $mensagens
  guid = "xpmcJN9WST7b980RjjoL92beO5U"
}
