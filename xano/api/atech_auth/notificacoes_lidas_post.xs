query "notificacoes/lidas" verb=POST {
  api_group = "atech_auth"
  description = "Qualquer perfil: marca uma notificação própria como lida, ou todas sem notificacao_id (add-notification-center)."
  auth = "user"
  input {
    int? notificacao_id?
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente", "tecnico", "cliente"]}
    } as $eu
    db.query "notificacao" {
      where = $db.notificacao.user_id == $eu.id && $db.notificacao.lida == false
      return = {type: "list"}
    } as $pendentes
    foreach ($pendentes) {
      each as $aviso {
        conditional {
          if ($input.notificacao_id == null || $aviso.id == $input.notificacao_id) {
            db.patch "notificacao" {
              field_name = "id"
              field_value = $aviso.id
              data = {lida: true}
            } as $marcada
          }
        }
      }
    }
  }
  response = {success: true}
  guid = "WpbZsOeANF6O0IN2HfQPm5LqmI0"
}
