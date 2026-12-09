query "portal/mensagens" verb=GET {
  api_group = "atech_os"
  description = "Perfil cliente: mensagens de uma ordem própria (add-order-messages)."
  auth = "user"
  input {
    int os_servicos_id
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["cliente"]}
    } as $eu
    db.get "os_servicos" {
      field_name = "id"
      field_value = $input.os_servicos_id
    } as $ordem
    precondition ($ordem != null && $eu.cliente_id != null && $ordem.cliente_id == $eu.cliente_id) {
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
  guid = "4XvQahUne05Srt3HdRts14icw2k"
}
