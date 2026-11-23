# Design: Confirmação do e-mail por código

## Decisions

### D1. O código nasce e é conferido no Xano

Se o código fosse devolvido à aplicação para ela enviar, qualquer um que chamasse a API de cadastro diretamente o receberia e confirmaria um e-mail alheio. Por isso o Xano gera o código, guarda só o `sha256(código + id da conta)`, envia o e-mail e confere a resposta. O código é formado pelos 6 primeiros dígitos decimais do SHA-256 de um UUID v4 (o XanoScript não tem gerador numérico; os dígitos de um hash são uniformes).

### D2. Limites

- Validade de 15 minutos (`codigo_expira`).
- Até 5 tentativas erradas por código (`codigo_tentativas`); depois, só com um novo código.
- Reenvio no máximo a cada 60 segundos (`codigo_enviado_em`).
- A resposta do reenvio é sempre a mesma, exista a conta ou não, para não revelar quem tem cadastro.

### D3. Contas existentes

`email_verificado` tem padrão `true`: as contas já criadas (equipe, clientes e contas de teste) continuam entrando. Só o autocadastro cria a conta com `false`.

### D4. Falha no envio não perde o cadastro

O cadastro é gravado mesmo se o SendGrid recusar o envio; a resposta informa `codigo_enviado: false` e a tela orienta a pedir outro código. Sem `SENDGRID_API_KEY` no Xano, o envio falha do mesmo jeito.

### D5. Modo demonstração

Não há e-mail real: o código é guardado em memória e exibido na tela de confirmação com o aviso "Modo demonstração". No modo Xano, o código nunca aparece na tela.

### D6. Avisos da ordem pelo SendGrid

O `Notifier` da aplicação troca a API do Brevo pela do SendGrid (`POST https://api.sendgrid.com/v3/mail/send`, `Authorization: Bearer`), mantendo as regras: só com chave e remetente configurados, nunca para domínios de teste ou cadastros anonimizados, falha sem desfazer a operação.
