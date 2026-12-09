# Proposal: Fornecedores e reposição do estoque

## Why

O estoque já avisa quando uma peça está baixa, mas a reposição continua fora do sistema: ninguém registra de quem a peça foi comprada, quanto custou ou se o pedido já chegou. A entrada é digitada peça por peça. Uma assistência organizada sabe o que precisa comprar, faz o pedido ao fornecedor e, quando as peças chegam, dá entrada de tudo de uma vez.

## What Changes

- **Fornecedores:** cadastro com nome, CNPJ opcional (validado), e-mail, telefone e prazo de entrega; ativar e desativar.
- **Sugestão de reposição:** lista das peças ativas no mínimo ou abaixo dele que ainda não estão num pedido aberto, com a quantidade que leva a peça ao dobro do mínimo.
- **Pedido de compra:** fornecedor ativo, de 1 a 20 peças distintas, quantidade e custo unitário; número `PC-0001`; situação Aberto, Recebido ou Cancelado.
- **Recebimento:** dá entrada de todos os itens no estoque numa só transação (ou nenhum), com a movimentação "Pedido de compra PC-0001", e avisa os administradores.
- **Cancelamento:** só de pedido aberto, com motivo; o estoque não muda.
- **Quem pode:** administrador e atendente (permissão de gerenciar o estoque). Página `/admin/compras` no menu.
- **Xano:** tabelas `fornecedor`, `pedido_compra` e `pedido_compra_item`; endpoints de fornecedores e pedidos, com recebimento transacional.

## Capabilities

### New Capabilities

- `purchasing`: fornecedores, sugestão de reposição e pedidos de compra.

## Impact

- **Backend:** 3 tabelas, 1 função e 7 endpoints no grupo `atech_os`; reaproveita `atech_mover_estoque` e `atech_notificar`.
- **Código:** modelos `Supplier` e `PurchaseOrder`, regras em `domain/purchasing.py`, `PurchasingRepository` (demonstração e Xano), `PurchasingService`, página de compras.
- **Testes:** CNPJ, regras do pedido, recebimento tudo-ou-nada, permissões e sugestão.

## Out of Scope

- Recebimento parcial de um pedido.
- Envio do pedido ao fornecedor por e-mail (depende do SendGrid).
- Contas a pagar e nota fiscal.
