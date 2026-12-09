# Proposal: Fotos do equipamento na ordem de serviço

## Why

Hoje o estado do equipamento fica só no texto: "tela trincada", "carcaça riscada". Quando o cliente reclama de um dano que já existia, a assistência não tem como provar. O cliente também não vê o que foi trocado. Uma assistência atual fotografa o equipamento na entrada, no diagnóstico, no reparo e na entrega, e mostra essas fotos ao cliente.

## What Changes

- **Galeria na ordem:** a equipe anexa fotos ao detalhe da ordem, cada uma com a etapa (Entrada, Diagnóstico, Reparo ou Entrega), uma legenda opcional e a escolha de mostrar ou não ao cliente.
- **Regras:** até 10 fotos por ordem; JPG, PNG ou WEBP de até 5 MB, conferidos pelo conteúdo do arquivo e não pela extensão; legenda de até 120 caracteres; nada é anexado a uma ordem cancelada.
- **Quem pode:** a equipe anexa, mas o técnico só nas próprias ordens; só quem enviou a foto ou o administrador a remove.
- **Portal:** o cliente vê, no detalhe da própria ordem, só as fotos marcadas como visíveis.
- **Privacidade:** as fotos ficam no armazenamento privado do Xano; a aplicação recebe links assinados que expiram em 1 hora.
- **Xano:** tabela `os_foto`, endpoints `GET/POST /os_fotos`, `DELETE /os_fotos/{os_foto_id}` e `GET /portal/fotos`.

## Capabilities

### Modified Capabilities

- `service-orders`: fotos do equipamento anexadas à ordem.
- `customer-portal`: fotos visíveis no detalhe da ordem.

## Impact

- **Backend:** 1 tabela e 4 endpoints no grupo `atech_os`.
- **Código:** modelo `OrderPhoto`, regras em `domain/photos.py`, `PhotoRepository` (demonstração e Xano), envio multipart no `XanoClient`, `PhotoService`, detalhe da ordem e portal.
- **Testes:** regras, serviço na demonstração, adaptador com servidor simulado e ponta a ponta.

## Out of Scope

- Edição ou recorte da imagem no navegador.
- Vídeos e outros tipos de arquivo.
- Fotos enviadas pelo próprio cliente.
