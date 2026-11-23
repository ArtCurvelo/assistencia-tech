# Tasks

## 1. Backend

- [ ] 1.1 `user`: `email_verificado` (padrão verdadeiro), hash, validade, tentativas e envio do código; função de envio pelo SendGrid; `signup_cliente` sem token e com código; `confirmar_email`; `reenviar_codigo`; `login` recusa conta não confirmada. Validar, simular e enviar após autorização.

## 2. Aplicação

- [ ] 2.1 Autenticação: cadastro pendente, confirmação e reenvio (demonstração e Xano); login recusado com orientação; testes.
- [ ] 2.2 Notificador pelo SendGrid no lugar do Brevo; testes.
- [ ] 2.3 Tela "Confirme seu e-mail" (código, reenviar) e redirecionamentos do cadastro e do login; teste de ponta a ponta.

## 3. Verificação

- [ ] 3.1 `pytest`, ponta a ponta, `openspec validate --strict`, verificador de contrato e envio real de um código e de um aviso pelo SendGrid.
