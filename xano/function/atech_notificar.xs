// Cria um aviso para cada destinatário (add-notification-center).
// destino: "cliente" (contas do cliente_id), "balcao" (admin e atendente), "admin",
// "tecnico_e_balcao" (tecnico_id e o balcão). exceto_id: quem fez a ação não se avisa.
function "atech_notificar" {
  input {
    text destino
    int? cliente_id?
    int? tecnico_id?
    int? exceto_id?
    text tipo
    text titulo
    text? texto?
    text? link?
  }
  stack {
    var $ids {
      value = []
    }
    conditional {
      if ($input.destino == "cliente" && $input.cliente_id != null) {
        db.query "user" {
          where = $db.user.cliente_id == $input.cliente_id && $db.user.role == "cliente" && $db.user.ativo
          return = {type: "list"}
        } as $clientes
        var.update $ids {
          value = $clientes|map:$$.id
        }
      }
    }
    conditional {
      if ($input.destino == "balcao" || $input.destino == "tecnico_e_balcao") {
        db.query "user" {
          where = ($db.user.role == "admin" || $db.user.role == "atendente") && $db.user.ativo
          return = {type: "list"}
        } as $balcao
        var.update $ids {
          value = $ids|merge:($balcao|map:$$.id)
        }
      }
    }
    conditional {
      if ($input.destino == "admin") {
        db.query "user" {
          where = $db.user.role == "admin" && $db.user.ativo
          return = {type: "list"}
        } as $admins
        var.update $ids {
          value = $admins|map:$$.id
        }
      }
    }
    conditional {
      if ($input.destino == "tecnico_e_balcao" && $input.tecnico_id != null) {
        var.update $ids {
          value = $ids|push:$input.tecnico_id
        }
      }
    }
    var $criados {
      value = 0
    }
    foreach ($ids|unique) {
      each as $destinatario {
        conditional {
          if ($destinatario != $input.exceto_id) {
            db.add "notificacao" {
              data = {
                user_id: $destinatario,
                tipo: $input.tipo,
                titulo: $input.titulo,
                texto: $input.texto,
                link: $input.link,
                lida: false
              }
            } as $aviso
            var.update $criados {
              value = $criados + 1
            }
          }
        }
      }
    }
  }
  response = $criados
  guid = "5N5Ym93iPzyvcC6JTh5mTka0ue0"
}
