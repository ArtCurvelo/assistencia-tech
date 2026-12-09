query "os_mensagens" verb=POST {
  api_group = "atech_os"
  description = "Colaboradores: escreve ao cliente na ordem; técnico só nas próprias; avisa o cliente (add-order-messages)."
  auth = "user"
  input {
    int os_servicos_id
    text texto filters=trim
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
    precondition ($eu.role != "tecnico" || $ordem.user_id == $eu.id) {
      error_type = "accessdenied"
      error = "Esta ordem pertence a outro técnico; você pode apenas consultá-la."
    }
    precondition ($input.texto != "" && ($input.texto|strlen) <= 1000) {
      error_type = "inputerror"
      error = "A mensagem deve ter de 1 a 1000 caracteres."
    }
    db.add "os_mensagem" {
      data = {os_servicos_id: $ordem.id, autor_id: $eu.id, autor_nome: $eu.name, do_cliente: false, texto: $input.texto}
    } as $mensagem
    function.run "atech_codigo_os" {
      input = {os_servicos_id: $ordem.id}
    } as $codigo
    function.run "atech_notificar" {
      input = {
        destino: "cliente",
        cliente_id: $ordem.cliente_id,
        exceto_id: $eu.id,
        tipo: "mensagem",
        titulo: "Nova mensagem na " ~ $codigo,
        texto: $eu.name ~ " escreveu.",
        link: "/minha-conta/ordens/" ~ $codigo
      }
    } as $avisos
  }
  response = $mensagem
  guid = "Gjb35Dt13DJJKscfFIfrd8YwJZA"
}
