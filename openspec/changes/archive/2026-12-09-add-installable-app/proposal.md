# Proposal: Aplicativo instalável (PWA)

## Why

Clientes e técnicos usam o sistema principalmente pelo celular: o técnico na bancada, o cliente acompanhando a ordem. Hoje eles precisam abrir o navegador e digitar o endereço. Um aplicativo instalável coloca o Assistência TECH na tela inicial, abre em tela cheia como um app e mostra uma tela clara quando não há internet, sem publicar nada nas lojas e sem manter um segundo código.

## What Changes

- **Instalar:** o site vira um Progressive Web App, com manifesto (nome, cores e ícones da marca) e um botão "📲 Instalar app" que aparece no cabeçalho e no menu da equipe quando o navegador permite instalar.
- **Ícones:** ícones 192 e 512 px, ícone "maskable" para Android e ícone para iPhone, gerados a partir do logo por `tools/make_app_icons.py`.
- **Atalhos:** ao segurar o ícone, "Minhas ordens", "Painel da equipe" e "Consultar uma ordem".
- **Sem internet:** o service worker guarda só arquivos estáticos e mostra a página "Você está sem internet" quando a navegação falha.
- **Privacidade:** dados das ordens, do portal e das contas nunca ficam guardados no aparelho.

## Capabilities

### New Capabilities

- `installable-app`: instalação, tela cheia, atalhos e página sem conexão.

## Impact

- **Código:** `assets/manifest.webmanifest`, `assets/sw.js`, `assets/pwa.js`, `assets/offline.html`, `assets/icons/`, tags no `<head>` e botão de instalação no layout.
- **Backend:** nenhum.
- **Implantação:** o Render já serve HTTPS, exigido pelo service worker.

## Out of Scope

- Uso completo sem internet (as ordens dependem do backend).
- Notificações push (exigem um serviço de envio; ficam para depois do SendGrid).
- Publicação na Play Store ou App Store.
