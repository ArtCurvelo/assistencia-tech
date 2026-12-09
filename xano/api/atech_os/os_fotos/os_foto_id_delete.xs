query "os_fotos/{os_foto_id}" verb=DELETE {
  api_group = "atech_os"
  description = "Quem enviou a foto ou o administrador: remove a foto e o arquivo (add-order-photos)."
  auth = "user"
  input {
    int os_foto_id {
      table = "os_foto"
    }
  }
  stack {
    function.run "atech_usuario_autorizado" {
      input = {user_id: $auth.id, roles: ["admin", "atendente", "tecnico"]}
    } as $eu
    db.get "os_foto" {
      field_name = "id"
      field_value = $input.os_foto_id
    } as $foto
    precondition ($foto != null) {
      error_type = "notfound"
      error = "Foto não encontrada."
    }
    precondition ($eu.role == "admin" || $foto.autor_id == $eu.id) {
      error_type = "accessdenied"
      error = "Só quem enviou a foto ou o administrador pode removê-la."
    }
    db.del "os_foto" {
      field_name = "id"
      field_value = $foto.id
    }
    conditional {
      if ($foto.foto != null) {
        storage.delete_file {
          pathname = $foto.foto.path
        }
      }
    }
  }
  response = {success: true}
  guid = "DaMS54krDm1XiLD037SeE8ldRdY"
}
