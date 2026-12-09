# Tasks

## 1. App instalável

- [x] 1.1 Manifesto com nome, cores, ícones e atalhos; tags no `<head>` (manifesto, tema, ícone do iPhone).
- [x] 1.2 Ícones 192, 512, maskable e apple-touch gerados por `tools/make_app_icons.py`.
- [x] 1.3 Service worker com cache só de estáticos e página "sem internet"; registro e botão "Instalar app".

## 2. Verificação

- [x] 2.1 Conferir no navegador o manifesto, o registro do service worker e a página sem conexão; `openspec validate --strict` (a página sem conexão foi conferida no ar, mas não com a rede cortada).
- [ ] 2.2 Instalar no celular a partir do site publicado (após o envio ao GitHub autorizado). Pendente: site publicado em 09/12, falta o teste no aparelho.

## Registro de verificação (2026-12-09)

- **Navegador (local):** `/manifest.webmanifest`, ícones e `/offline.html` respondem 200; o service worker se registra sozinho (corrigido para registrar mesmo quando o React insere o script depois do evento `load`); botão de instalar presente.
- **Não verificado:** a página sem conexão sendo exibida de fato com a rede cortada, e a instalação no celular (depende do site publicado).
- **pytest:** `tests/test_installable_app.py` (3 testes: manifesto aponta para ícones reais com o tamanho declarado, service worker só guarda arquivos estáticos públicos, cabeçalho declara manifesto e script).
