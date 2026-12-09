# Proposal: Mensagens na ordem de serviço

## Why

Hoje a conversa entre o cliente e a assistência acontece fora do sistema: telefone, WhatsApp pessoal do técnico, recados no balcão. Nada fica registrado junto da ordem, e quem pega o atendimento depois não sabe o que foi combinado. Uma conversa dentro da ordem mantém o histórico e avisa o outro lado.

## What Changes

- **Conversa na ordem:** a equipe escreve ao cliente no detalhe da ordem; o cliente responde no portal. As mensagens aparecem em ordem cronológica, com autor, lado (Cliente ou Equipe) e data.
- **Regras:** texto de 1 a 1000 caracteres; o técnico conversa só nas ordens atribuídas a ele; o cliente só nas próprias ordens e não em ordens canceladas.
- **Avisos:** a mensagem do cliente avisa o técnico da ordem, os administradores e os atendentes; a mensagem da equipe avisa o cliente (central de notificações).
- **Xano:** tabela `os_mensagem` e endpoints `GET/POST /os_mensagens` e `GET/POST /portal/mensagens`.

## Capabilities

### Modified Capabilities

- `service-orders`: conversa da equipe com o cliente na ordem.
- `customer-portal`: conversa do cliente com a assistência.

## Impact

- **Backend:** 1 tabela e 4 endpoints no grupo `atech_os`.
- **Código:** modelo `OrderMessage`, `MessageRepository` (demonstração e Xano), `MessageService`, painel de conversa no detalhe da ordem e no portal.
- **Testes:** serviço na demonstração, permissões e adaptador.

## Out of Scope

- Anexos nas mensagens (as fotos têm a própria galeria).
- Edição e exclusão de mensagens.
- Indicador de "digitando" e entrega em tempo real.
