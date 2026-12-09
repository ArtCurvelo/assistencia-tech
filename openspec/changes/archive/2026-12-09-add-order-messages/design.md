# Design: Mensagens na ordem

## D1. O autor vem do token

Os endpoints não recebem autor: `autor_id` e `autor_nome` vêm do usuário autenticado, e `do_cliente` é definido pelo endpoint (`/os_mensagens` grava `false`, `/portal/mensagens` grava `true`). Ninguém consegue escrever em nome de outra pessoa.

## D2. Endpoints separados para equipe e cliente

O cliente usa `/portal/mensagens`, que confere `cliente_id` do token contra a ordem e responde "ordem não encontrada" para ordens de outros clientes. A equipe usa `/os_mensagens`, com a regra do técnico responsável.

## D3. Avisos pela central

Cada mensagem chama `atech_notificar` no backend (D1 de add-notification-center). Não há indicador de leitura por mensagem: o aviso não lido cumpre esse papel.

## D4. Interface

Balões alinhados à direita para quem está vendo e à esquerda para o outro lado; o formulário é limpo após enviar. A conversa carrega junto com a ordem, como segundo evento do `on_load`.
