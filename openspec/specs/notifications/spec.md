# notifications Specification

## Purpose
Define os avisos ao cliente do Assistência TECH: e-mail na abertura e a cada mudança de status da ordem, sem prejudicar a operação, e o aviso pelo WhatsApp acionado pela equipe, além da central de notificações (sino) dentro do sistema para a equipe e para o cliente.

## Requirements

### Requirement: Aviso por e-mail ao cliente

Quando o envio de e-mail estiver configurado, o sistema SHALL enviar ao e-mail do cliente um aviso na abertura da ordem e a cada mudança de status, com o código da ordem, o novo status, o que acontece em seguida e o link da consulta pública. O aviso MUST NOT conter valores, diagnóstico ou dados pessoais além do primeiro nome.

#### Scenario: Orçamento pronto
- **WHEN** o técnico move a ordem para Aguardando aprovação
- **THEN** o cliente recebe um e-mail avisando que o orçamento está disponível no portal

### Requirement: Envio de avisos sem prejudicar a operação

Uma falha no envio MUST NOT desfazer nem impedir a operação que gerou o aviso. Sem configuração de e-mail, no modo demonstração, para cadastros anonimizados e para endereços de domínios reservados a testes, nenhum e-mail SHALL ser enviado.

#### Scenario: Serviço de e-mail fora do ar
- **WHEN** o envio falha ao mover a ordem para Concluído
- **THEN** a ordem fica Concluída e a falha é registrada no log

#### Scenario: Cliente de teste
- **WHEN** o e-mail do cliente termina em `@exemplo.test`
- **THEN** nenhum e-mail é enviado

### Requirement: Aviso pelo WhatsApp

O detalhe da ordem SHALL oferecer à equipe o botão "Avisar pelo WhatsApp", que abre uma conversa com o telefone do cliente e a mensagem do status atual já escrita. O botão MUST NOT aparecer quando o cliente não tem telefone válido.

#### Scenario: Ordem pronta para retirada
- **WHEN** a atendente aciona o botão numa ordem Concluída
- **THEN** o WhatsApp abre com o número do cliente e a mensagem de que o equipamento está pronto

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
