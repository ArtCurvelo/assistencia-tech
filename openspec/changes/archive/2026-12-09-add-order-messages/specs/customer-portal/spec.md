# Spec Delta

## ADDED Requirements

### Requirement: Conversa do cliente no portal

O detalhe da ordem no portal SHALL mostrar a conversa com a assistência e SHALL permitir que o cliente escreva mensagens de 1 a 1000 caracteres nas próprias ordens que não estejam canceladas. Cada mensagem do cliente SHALL avisar o técnico da ordem, os administradores e os atendentes. O cliente MUST NOT ler nem escrever na conversa de ordens de outros clientes.

#### Scenario: Pergunta da cliente
- **WHEN** a cliente pergunta a previsão de entrega pelo portal
- **THEN** a mensagem aparece na conversa e o técnico da ordem recebe o aviso no sino

#### Scenario: Ordem de outro cliente
- **WHEN** um cliente tenta escrever numa ordem que não é dele
- **THEN** a resposta é "ordem não encontrada"
