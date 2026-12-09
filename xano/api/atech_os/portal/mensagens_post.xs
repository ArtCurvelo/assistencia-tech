query "portal/mensagens" verb=POST {
  api_group = "atech_os"
  description = "Perfil cliente: escreve à equipe numa ordem própria não cancelada; avisa o técnico e o balcão (add-order-messages)."
  auth = "user"
  input {
    int os_servicos_id
    text texto filters=trim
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
    precondition ($ordem.status != "cancelado") {
      error_type = "inputerror"
      error = "Esta ordem foi cancelada; fale com a assistência pelo telefone."
    }
    precondition ($input.texto != "" && ($input.texto|strlen) <= 1000) {
      error_type = "inputerror"
      error = "A mensagem deve ter de 1 a 1000 caracteres."
    }
    db.add "os_mensagem" {
      data = {os_servicos_id: $ordem.id, autor_id: $eu.id, autor_nome: $eu.name, do_cliente: true, texto: $input.texto}
    } as $mensagem
    function.run "atech_codigo_os" {
      input = {os_servicos_id: $ordem.id}
    } as $codigo
    function.run "atech_notificar" {
      input = {
        destino: "tecnico_e_balcao",
        tecnico_id: $ordem.user_id,
        exceto_id: $eu.id,
        tipo: "mensagem",
        titulo: "Nova mensagem na " ~ $codigo,
        texto: $eu.name ~ " escreveu.",
        link: "/admin/ordens/" ~ $codigo
      }
    } as $avisos
  }
  response = $mensagem
  guid = "Y8qLtUJjBGAo8q6CkKC4FrgDLxs"
}
