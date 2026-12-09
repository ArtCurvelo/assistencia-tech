# Spec Delta

## ADDED Requirements

### Requirement: Fotos no portal do cliente

O detalhe da ordem no portal SHALL mostrar as fotos da ordem marcadas como visíveis para o cliente. O cliente MUST NOT ver fotos ocultas nem fotos de ordens de outros clientes, e MUST NOT anexar ou remover fotos.

#### Scenario: Foto oculta
- **WHEN** o técnico anexa uma foto interna sem marcar "Mostrar ao cliente"
- **THEN** a foto aparece para a equipe, mas não no portal do cliente

#### Scenario: Ordem de outro cliente
- **WHEN** um cliente pede as fotos de uma ordem que não é dele
- **THEN** a resposta é "ordem não encontrada"
