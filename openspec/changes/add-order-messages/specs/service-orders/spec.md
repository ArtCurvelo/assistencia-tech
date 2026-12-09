# Spec Delta

## ADDED Requirements

### Requirement: Conversa da equipe com o cliente

O detalhe da ordem SHALL mostrar as mensagens trocadas com o cliente, em ordem cronológica, com autor, lado e data, e SHALL permitir que a equipe escreva mensagens de 1 a 1000 caracteres. O técnico MUST escrever somente nas ordens atribuídas a ele. O autor de cada mensagem MUST ser o usuário autenticado, e cada mensagem da equipe SHALL avisar o cliente na central de notificações.

#### Scenario: Resposta do técnico
- **WHEN** o técnico responsável escreve "A peça chegou" na ordem
- **THEN** a mensagem aparece na conversa como Equipe e a cliente recebe o aviso de nova mensagem

#### Scenario: Técnico de outra ordem
- **WHEN** um técnico tenta escrever numa ordem de outro técnico
- **THEN** o envio é recusado por falta de permissão
