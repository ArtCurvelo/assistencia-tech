# purchasing Specification

## Purpose
Define o cadastro de fornecedores, a sugestão de reposição das peças abaixo do mínimo e os pedidos de compra do Assistência TECH, com recebimento tudo-ou-nada no estoque e cancelamento com motivo.

## Requirements

### Requirement: Cadastro de fornecedores

Administradores e atendentes SHALL cadastrar fornecedores com nome, CNPJ opcional, e-mail, telefone e prazo de entrega, e SHALL poder ativá-los e desativá-los. O nome e o CNPJ MUST ser únicos, e um CNPJ com dígitos verificadores inválidos MUST ser recusado. Técnicos e clientes MUST NOT acessar as compras.

#### Scenario: CNPJ inválido
- **WHEN** a atendente cadastra um fornecedor com o CNPJ 11.222.333/0001-82
- **THEN** o cadastro é recusado com a mensagem de CNPJ inválido

#### Scenario: Técnico sem permissão
- **WHEN** um técnico abre a página de compras
- **THEN** o acesso é negado

### Requirement: Sugestão de reposição

A página de compras SHALL listar as peças ativas com estoque no mínimo ou abaixo dele que não estejam em um pedido aberto, com a quantidade sugerida para levar a peça ao dobro do mínimo.

#### Scenario: Peça esgotada
- **WHEN** o teclado tem 0 unidades e mínimo 1
- **THEN** ele aparece na sugestão com quantidade 2, até entrar num pedido aberto

### Requirement: Pedido de compra e recebimento

O sistema SHALL abrir pedidos de compra para um fornecedor ativo com 1 a 20 peças distintas, quantidade de 1 a 10000 e custo unitário maior que zero. Receber um pedido aberto SHALL dar entrada de todos os itens no estoque numa única operação, registrando a movimentação com o número do pedido, e MUST NOT dar entrada parcial se algum item falhar. Um pedido SHALL ser cancelado somente enquanto aberto, com motivo, sem alterar o estoque.

#### Scenario: Recebimento
- **WHEN** a atendente recebe o pedido PC-0001 com 2 teclados e 3 baterias
- **THEN** o estoque das duas peças aumenta, as movimentações citam "Pedido de compra PC-0001" e o pedido fica Recebido

#### Scenario: Receber de novo
- **WHEN** alguém tenta receber um pedido já recebido
- **THEN** a operação é recusada e o estoque não muda
