# Spec Delta

## ADDED Requirements

### Requirement: Envio de e-mail pelo SendGrid

Os e-mails do sistema (código de confirmação e avisos da ordem) SHALL ser enviados pela API do SendGrid, com a chave e o remetente lidos de variáveis de ambiente do Xano e do servidor da aplicação. A chave MUST NOT ficar no repositório nem aparecer em logs.

#### Scenario: Chave não configurada
- **WHEN** a aplicação roda sem `SENDGRID_API_KEY`
- **THEN** nenhum aviso de ordem é enviado e as operações funcionam normalmente
