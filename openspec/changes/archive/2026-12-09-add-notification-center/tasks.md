# Tasks

## 1. Domínio

- [x] 1.1 Modelo `Notification` e regras de destinatário (status, solicitação, decisão, avaliação, estoque baixo, mensagem); testes.

## 2. Backend Xano

- [x] 2.1 Tabela `notificacao`, funções `atech_notificar` e `atech_codigo_os`, endpoints `GET /notificacoes` e `POST /notificacoes/lidas`; avisos nos endpoints que mudam a ordem e em `atech_mover_estoque`; validar.
- [x] 2.2 Simular e enviar ao Xano após autorização; atualizar a cópia OpenAPI.
- [x] 2.3 `XanoNotificationRepository`, contratos e contrato-alvo.

## 3. Aplicação

- [x] 3.1 Repositório em memória que gera os avisos ao gravar a ordem; `NotificationService`.
- [x] 3.2 Sino no cabeçalho do painel e do portal, com contador, lista, abrir e marcar como lidas.

## 4. Verificação

- [x] 4.1 `pytest`, `openspec validate --strict`, navegador no modo demonstração e roteiro no Xano real (o roteiro no Xano real foi pulado por decisão do usuário em 09/12; contrato 57 de 57 conferido no Xano).

## Registro de verificação (2026-12-09)

- **Xano:** simulação revisada (6 tabelas, 4 funções e 17 endpoints novos; 5 itens existentes só com os avisos; a tabela `user` ficou de fora para não apagar a etiqueta do Xano) e envio autorizado (93 documentos, 27 GUIDs registrados). Nova simulação: "No changes to push".
- **Contrato:** 57 de 57 endpoints no Xano real; cópias em `docs/xano-openapi/` atualizadas.
- **Roteiro no Xano real:** pulado por decisão do usuário em 09/12; `python -m tools.verify_collab_live --demo` passa e o script fica pronto para rodar com `--xano`.
