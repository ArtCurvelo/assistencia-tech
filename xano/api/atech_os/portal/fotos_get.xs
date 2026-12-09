query "portal/fotos" verb=GET {
  api_group = "atech_os"
  description = "Perfil cliente: fotos visíveis de uma ordem própria (add-order-photos)."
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
    function.run "atech_fotos_da_os" {
      input = {os_servicos_id: $ordem.id, somente_visiveis: true}
    } as $fotos
  }
  response = $fotos
  guid = "Psas7dmZ6fPpviRlXX0wiAYa3XI"
}
