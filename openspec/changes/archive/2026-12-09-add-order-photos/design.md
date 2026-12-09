# Design: Fotos do equipamento

## D1. Armazenamento privado com link assinado

O arquivo vai para o armazenamento do Xano com `storage.create_image` e `access = "private"`. A coluna `foto` (tipo `image`) guarda os metadados. Ao listar, o endpoint gera `storage.sign_private_url` com validade de 1 hora. Assim, uma foto nunca fica num endereço público permanente: quem não passa pela autorização do endpoint não consegue o link.

## D2. O tipo do arquivo vem do conteúdo

A extensão do nome é ignorada. `domain/photos.sniff_mime` lê os primeiros bytes (assinaturas JPEG, PNG e WEBP) e o nome salvo recebe a extensão correta. O Xano confere de novo: `storage.create_image` só aceita imagem.

## D3. Envio multipart

O `XanoClient` ganha o parâmetro `files` (repassado ao `httpx`), sem fixar o `Content-Type`: o `httpx` monta o limite do multipart. O cache de leitura é limpo como em qualquer escrita.

## D4. Autorização em duas camadas

O `PhotoService` confere a permissão antes de chamar o repositório. O endpoint repete as regras com `atech_usuario_autorizado` e a dona da ordem (`os_servicos.tecnico_id` para o técnico; `cliente_id` no portal), porque o backend nunca confia na aplicação.

## D5. Modo demonstração

As fotos ficam em memória como `data:` URLs, sem rede, para a demonstração e os testes funcionarem iguais.

## D6. Interface

O detalhe da ordem usa `rx.upload` (um arquivo por vez) com etapa, legenda e "Mostrar ao cliente". As fotos aparecem numa grade agrupada pela ordem de envio, com a etapa como selo; clicar abre a imagem em tamanho real numa nova aba.
