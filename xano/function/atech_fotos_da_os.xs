// Fotos de uma ordem com link assinado de 1 hora (add-order-photos).
// somente_visiveis = true para o portal do cliente.
function "atech_fotos_da_os" {
  input {
    int os_servicos_id
    bool somente_visiveis
  }
  stack {
    db.query "os_foto" {
      where = $db.os_foto.os_servicos_id == $input.os_servicos_id
      sort = {id: "asc"}
      return = {type: "list"}
    } as $fotos
    var $saida {
      value = []
    }
    foreach ($fotos) {
      each as $foto {
        conditional {
          if ($foto.foto != null && (!$input.somente_visiveis || $foto.visivel_cliente)) {
            storage.sign_private_url {
              pathname = $foto.foto.path
              ttl = 3600
            } as $url
            var.update $saida {
              value = $saida|push:{id: $foto.id, os_servicos_id: $foto.os_servicos_id, etapa: $foto.etapa, legenda: $foto.legenda, url: $url, autor: $foto.autor, autor_id: $foto.autor_id, visivel_cliente: $foto.visivel_cliente, created_at: $foto.created_at}
            }
          }
        }
      }
    }
  }
  response = $saida
  guid = "GEtgTG9IFiO4bUJXPhM4v1AorXw"
}
