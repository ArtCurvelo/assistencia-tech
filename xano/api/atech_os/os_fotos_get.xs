query "os_fotos" verb=GET {
  api_group = "atech_os"
  description = "Colaboradores: fotos de uma ordem, com links assinados de 1 hora (add-order-photos)."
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
    function.run "atech_fotos_da_os" {
      input = {os_servicos_id: $ordem.id, somente_visiveis: false}
    } as $fotos
  }
  response = $fotos
  guid = "kmhV_JB28J5UBEjp1E6ql8SQnEs"
}
