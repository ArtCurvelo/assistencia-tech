# Tasks

## 1. Aplicação

- [x] 1.1 Modelo `OrderMessage`, `MessageRepository` em memória e `MessageService` com as regras de autor, técnico responsável, cliente dono e ordem cancelada; testes.
- [x] 1.2 Painel de conversa no detalhe da ordem e no portal.

## 2. Backend Xano

- [x] 2.1 Tabela `os_mensagem` e endpoints `GET/POST /os_mensagens`, `GET/POST /portal/mensagens` com avisos; validar.
- [x] 2.2 Simular e enviar ao Xano após autorização; atualizar a cópia OpenAPI.
- [x] 2.3 `XanoMessageRepository`, contratos e contrato-alvo.

## 3. Verificação

- [x] 3.1 `pytest`, `openspec validate --strict`, navegador no modo demonstração e roteiro no Xano real (o roteiro no Xano real foi pulado por decisão do usuário em 09/12; contrato 57 de 57 conferido no Xano).

## Registro de verificação (2026-12-09)

- **Xano:** simulação revisada (6 tabelas, 4 funções e 17 endpoints novos; 5 itens existentes só com os avisos; a tabela `user` ficou de fora para não apagar a etiqueta do Xano) e envio autorizado (93 documentos, 27 GUIDs registrados). Nova simulação: "No changes to push".
- **Contrato:** 57 de 57 endpoints no Xano real; cópias em `docs/xano-openapi/` atualizadas.
- **Roteiro no Xano real:** pulado por decisão do usuário em 09/12; `python -m tools.verify_collab_live --demo` passa e o script fica pronto para rodar com `--xano`.
