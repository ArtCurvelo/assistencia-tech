query "os_fotos" verb=POST {
  api_group = "atech_os"
  description = "Colaboradores: anexa uma foto JPG, PNG ou WEBP de até 5 MB à ordem; técnico só nas próprias; até 10 por ordem (add-order-photos)."
  auth = "user"
  input {
    int os_servicos_id
    enum? etapa? {
      values = ["entrada", "diagnostico", "reparo", "entrega"]
    }
    text? legenda? filters=trim
    bool? visivel_cliente?
    file? arquivo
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
    precondition ($ordem.status != "cancelado") {
      error_type = "inputerror"
      error = "Não é possível anexar fotos a uma ordem cancelada."
    }
    precondition ($input.arquivo != null) {
      error_type = "inputerror"
      error = "Escolha uma foto para enviar."
    }
    precondition ($input.legenda == null || ($input.legenda|strlen) <= 120) {
      error_type = "inputerror"
      error = "A legenda pode ter no máximo 120 caracteres."
    }
    db.query "os_foto" {
      where = $db.os_foto.os_servicos_id == $ordem.id
      return = {type: "list"}
    } as $existentes
    precondition (($existentes|count) < 10) {
      error_type = "inputerror"
      error = "Cada ordem pode ter no máximo 10 fotos."
    }
    storage.create_image {
      value = $input.arquivo
      access = "private"
      filename = $input.arquivo.name
    } as $arquivo
    conditional {
      if ($arquivo.size > 5242880) {
        storage.delete_file {
          pathname = $arquivo.path
        }
      }
    }
    precondition ($arquivo.size <= 5242880) {
      error_type = "inputerror"
      error = "A foto pode ter no máximo 5 MB."
    }
    function.run "atech_autor" {
      input = {user_id: $auth.id}
    } as $autor
    db.add "os_foto" {
      data = {
        os_servicos_id: $ordem.id,
        etapa: $input.etapa ?? "entrada",
        legenda: $input.legenda,
        foto: $arquivo,
        visivel_cliente: $input.visivel_cliente ?? true,
        autor: $autor,
        autor_id: $eu.id
      }
    } as $nova
    storage.sign_private_url {
      pathname = $nova.foto.path
      ttl = 3600
    } as $url
  }
  response = {id: $nova.id, os_servicos_id: $nova.os_servicos_id, etapa: $nova.etapa, legenda: $nova.legenda, url: $url, autor: $nova.autor, autor_id: $nova.autor_id, visivel_cliente: $nova.visivel_cliente, created_at: $nova.created_at}
  guid = "IMJO7GVvnDAcKgU7pOWphjQ81H4"
}
