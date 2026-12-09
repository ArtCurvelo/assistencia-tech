# Spec Delta

## ADDED Requirements

### Requirement: Central de notificações

O sistema SHALL mostrar a todo usuário autenticado um sino com a quantidade de notificações não lidas e a lista das 30 mais recentes. Abrir uma notificação SHALL levar à tela relacionada e marcá-la como lida, e o usuário SHALL poder marcar todas como lidas. Um usuário MUST ver somente as próprias notificações.

#### Scenario: Aviso não lido
- **WHEN** a cliente recebe um aviso de mudança de status
- **THEN** o sino do portal mostra 1 não lida e a lista traz o código da ordem e o novo status

#### Scenario: Abrir o aviso
- **WHEN** o técnico clica no aviso de nova mensagem
- **THEN** o detalhe da ordem é aberto e o aviso deixa de contar como não lido

### Requirement: Destinatários dos avisos

O backend SHALL criar os avisos no mesmo endpoint que realiza a ação: mudança de status para o cliente da ordem; solicitação pelo portal para administradores e atendentes; decisão sobre o orçamento para o técnico da ordem, administradores e atendentes; avaliação para administradores; peça que atinge o estoque mínimo numa saída para administradores e atendentes. Quem realizou a ação MUST NOT ser avisado dela, e contas inativas MUST NOT receber avisos.

#### Scenario: Orçamento aprovado
- **WHEN** a cliente aprova o orçamento no portal
- **THEN** o técnico da ordem, os administradores e os atendentes recebem "Orçamento aprovado" e a cliente não recebe aviso da própria ação

#### Scenario: Estoque no mínimo
- **WHEN** uma peça usada num orçamento deixa o estoque no mínimo
- **THEN** administradores e atendentes recebem "Estoque baixo" com a quantidade restante
