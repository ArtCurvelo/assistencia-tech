# Tasks

## 1. Domínio

- [x] 1.1 Modelo `OrderPhoto` e etapas; regras de envio (tipo real, tamanho, legenda, limite por ordem, ordem cancelada) e de remoção; testes.

## 2. Backend Xano

- [x] 2.1 Tabela `os_foto`, função `atech_fotos_da_os` e endpoints `GET/POST /os_fotos`, `DELETE /os_fotos/{os_foto_id}`, `GET /portal/fotos`; validar.
- [x] 2.3 Simular e enviar ao Xano após autorização; atualizar a cópia OpenAPI.
- [x] 2.2 Envio multipart no `XanoClient`, `XanoPhotoRepository`, contratos e contrato-alvo; testes com servidor simulado.

## 3. Aplicação

- [x] 3.1 `PhotoRepository` em memória e `PhotoService`; testes.
- [x] 3.2 Galeria e envio no detalhe da ordem; galeria no portal.

## 4. Verificação

- [x] 4.1 `pytest`, ponta a ponta, `openspec validate --strict` e roteiro no Xano real (o roteiro no Xano real foi pulado por decisão do usuário em 09/12; contrato 57 de 57 conferido no Xano).

## Registro de verificação (2026-12-09)

- **Xano:** simulação revisada (6 tabelas, 4 funções e 17 endpoints novos; 5 itens existentes só com os avisos; a tabela `user` ficou de fora para não apagar a etiqueta do Xano) e envio autorizado (93 documentos, 27 GUIDs registrados). Nova simulação: "No changes to push".
- **Contrato:** 57 de 57 endpoints no Xano real; cópias em `docs/xano-openapi/` atualizadas.
- **Roteiro no Xano real:** pulado por decisão do usuário em 09/12; `python -m tools.verify_collab_live --demo` passa e o script fica pronto para rodar com `--xano`.
