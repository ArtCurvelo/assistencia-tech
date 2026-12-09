query "notificacoes" verb=GET {
  api_group = "atech_auth"
  description = "Qualquer perfil: as 30 notificações mais recentes do próprio usuário (add-notification-center)."
  auth = "user"
  input {}
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente", "tecnico", "cliente"]}
    } as $eu
    db.query "notificacao" {
      where = $db.notificacao.user_id == $eu.id
      sort = {id: "desc"}
      return = {type: "list", paging: {page: 1, per_page: 30}}
    } as $avisos
  }
  response = $avisos
  guid = "Ve7Eaj00-EWTwWulpDoMFJfK3Ug"
}
