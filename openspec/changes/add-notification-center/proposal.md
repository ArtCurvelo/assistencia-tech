# Proposal: Central de notificações

## Why

Hoje ninguém é avisado dentro do sistema. A atendente só descobre uma solicitação nova se abrir o painel; o técnico não sabe que o cliente aprovou o orçamento; o cliente só vê o andamento se entrar no portal. O aviso por e-mail depende de um serviço externo que ainda não está configurado. Uma central de notificações resolve isso sem custo e funciona para todos os perfis.

## What Changes

- **Sino no cabeçalho:** todo usuário autenticado vê um sino com o número de avisos não lidos; ao abrir, aparecem as 30 notificações mais recentes. Clicar num aviso abre a tela relacionada e o marca como lido; há "Marcar todas como lidas".
- **Quem recebe o quê:**
  - mudança de status da ordem → o cliente (com o que acontece em seguida);
  - nova solicitação pelo portal → administrador e atendente;
  - decisão do cliente sobre o orçamento → técnico da ordem, administrador e atendente;
  - avaliação do atendimento → administrador;
  - peça que chega ao estoque mínimo por uma saída → administrador e atendente;
  - nova mensagem na ordem e pedido de compra recebido (mudanças add-order-messages e add-suppliers-purchasing).
- **Quem fez a ação não é avisado** da própria ação.
- **Sem consulta periódica:** o sino carrega ao abrir cada página e ao ser clicado, respeitando o limite de requisições do plano gratuito do Xano.
- **Xano:** tabela `notificacao`, função `atech_notificar` (escolhe os destinatários no próprio backend) chamada pelos endpoints que mudam a ordem, e endpoints `GET /notificacoes` e `POST /notificacoes/lidas`.

## Capabilities

### Modified Capabilities

- `notifications`: central de notificações dentro do sistema.

## Impact

- **Backend:** 1 tabela, 2 funções (`atech_notificar`, `atech_codigo_os`), 2 endpoints novos no grupo `atech_auth`; avisos acrescentados em `PATCH /os_servicos/{id}`, `portal/solicitacao`, `portal/decisao_orcamento`, `portal/avaliacao` e `atech_mover_estoque`.
- **Código:** modelo `Notification`, regras em `domain/notification_rules.py`, `NotificationRepository` (demonstração e Xano), `NotificationService`, sino nos cabeçalhos.
- **Testes:** regras de destinatário, serviço na demonstração e adaptador.

## Out of Scope

- Notificações push no celular (dependem do app instalável e de um serviço de envio).
- Preferências de quais avisos receber.
- Atualização em tempo real sem recarregar a página.
