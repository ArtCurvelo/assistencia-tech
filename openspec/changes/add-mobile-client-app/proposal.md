# Proposal: Aplicativo nativo do cliente

## Why

O cliente acompanha o conserto pelo celular. O app instalável (add-installable-app) já coloca o site na tela inicial, mas continua sendo o site: telas pensadas para o computador, login que depende do navegador e nenhum acesso aos recursos do aparelho. Um aplicativo nativo, feito só para o cliente, mostra o que importa em poucas telas, guarda a sessão no cofre do aparelho e abre caminho para notificações push e para a câmera.

## What Changes

- **Novo projeto `mobile/`:** aplicativo em React Native com Expo e TypeScript, para Android e iPhone, que roda no celular pelo Expo Go lendo um QR code.
- **Mesmo backend:** o app fala direto com os endpoints do portal no Xano, os mesmos que o site usa, sem endpoint novo e sem regra duplicada no aparelho.
- **Telas do cliente:** entrar; criar conta (o mesmo cadastro público do site); meus aparelhos e solicitar serviço (loja ou coleta por motoboy); assistente automático de dúvidas que encaminha ao atendente; minhas ordens com situação e previsão; detalhe da ordem com aparelho, linha do tempo, orçamento (aprovar ou recusar com motivo), fotos liberadas, conversa com a assistência e avaliação; avisos com contador e "marcar todas como lidas".
- **Sessão segura:** o token fica no armazenamento seguro do aparelho (Keychain no iPhone, Keystore no Android) e sai ao tocar em "Sair" ou quando o servidor recusa o token.
- **Modo demonstração:** dados fictícios no próprio app, para apresentar e testar sem internet e sem conta real.

## Capabilities

### New Capabilities

- `mobile-app`: aplicativo nativo do cliente, com sessão segura, ordens, orçamento, fotos, mensagens, avaliação, avisos e modo demonstração.

## Impact

- **Código:** pasta nova `mobile/` (Expo, TypeScript), independente da aplicação Reflex.
- **Backend:** nenhum endpoint novo; usa `auth/login`, `auth/me`, `portal/minhas_ordens`, `portal/decisao_orcamento`, `portal/avaliacao`, `portal/fotos`, `portal/mensagens` e `notificacoes`.
- **Implantação:** nenhuma no Render; o app é aberto pelo Expo Go.

## Out of Scope

- Telas da equipe (técnico e atendente) no app.
- Notificações push (exigem um serviço de envio; o app já tem a tela de avisos).
- Publicação na Play Store ou App Store e geração de APK.
- Pedidos da LGPD pelo app (continuam no site).
