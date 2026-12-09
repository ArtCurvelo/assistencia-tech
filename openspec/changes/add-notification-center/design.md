# Design: Central de notificações

## D1. Os avisos nascem no backend

Os destinatários são escolhidos pela função `atech_notificar` no Xano, dentro do mesmo endpoint que muda a ordem. Assim, nenhum cliente consegue criar avisos para outra pessoa e nenhum aviso depende de a aplicação lembrar de enviá-lo. O endpoint de leitura usa só o usuário do token: não existe `user_id` de entrada.

## D2. Uma linha por destinatário

`notificacao` guarda `user_id`, `tipo`, `titulo`, `texto`, `link` e `lida`. Uma linha por pessoa deixa "lida" individual e a consulta simples (índice por `user_id`).

## D3. Regras iguais nos dois modos

`domain/notification_rules.py` descreve quem recebe cada aviso. O modo demonstração aplica essas regras ao gravar a ordem (diferença antes/depois); o Xano aplica as mesmas no backend. Os testes conferem as regras.

## D4. Sem polling

O plano gratuito do Xano limita as requisições. O sino carrega ao montar o cabeçalho (uma vez por página) e ao ser aberto. Não há consulta periódica.

## D5. Código da ordem no backend

`atech_codigo_os` monta `OS-AAAA-NNNNN` com `sprintf`, igual à aplicação, para os títulos e links dos avisos.
