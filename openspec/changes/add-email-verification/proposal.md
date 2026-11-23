# Proposal: Confirmação do e-mail por código e envio pelo SendGrid

## Why

Hoje qualquer pessoa cria uma conta com um e-mail que não é dela, e os avisos da ordem (que agora saem por e-mail) iriam para esse endereço. Confirmar o e-mail com um código enviado a ele garante que o cliente é dono do endereço onde vai receber a ordem de serviço e as atualizações. O envio passa a usar o SendGrid, o serviço escolhido para o projeto.

## What Changes

- **Cadastro com confirmação:** depois de preencher o cadastro, o cliente recebe no e-mail um código de 6 dígitos e só entra no portal depois de digitá-lo na tela "Confirme seu e-mail". O código vale 15 minutos e aceita até 5 tentativas; o cliente pode pedir outro código (no máximo 1 por minuto).
- **Login de conta não confirmada:** recusado com a orientação de confirmar o e-mail, e a tela oferece reenviar o código.
- **Contas existentes:** continuam confirmadas (nada muda para quem já tem conta).
- **SendGrid:**
  - o Xano gera, guarda (somente o hash) e envia o código pela API do SendGrid, com a chave em variável de ambiente do Xano;
  - os avisos de status da ordem (pedido recebido, orçamento, pronto para retirada, entregue…) saem da aplicação pelo SendGrid, no lugar do Brevo.
- **Telefone:** continua o botão "Avisar pelo WhatsApp" para a equipe (sem SMS automático).

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `user-auth`: cadastro com confirmação do e-mail por código.
- `notifications`: envio pelo SendGrid.

## Impact

- **Backend:** tabela `user` (confirmação e código), `auth/signup_cliente`, `auth/login`, novos `auth/confirmar_email` e `auth/reenviar_codigo`, função de envio pelo SendGrid.
- **Configuração:** no Xano, `SENDGRID_API_KEY` e `SENDGRID_FROM`; no Render, `SENDGRID_API_KEY` e `ASSISTENCIA_EMAIL_FROM`. Nunca no repositório.
- **Código:** autenticação (demonstração e Xano), tela de confirmação, notificador.
- **Testes:** domínio, serviço, adaptador simulado e ponta a ponta.
