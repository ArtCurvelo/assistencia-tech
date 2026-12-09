# Design: Fornecedores e reposição

## D1. Recebimento em transação

`POST /pedidos_compra/{id}/receber` chama `atech_mover_estoque` (tipo entrada) para cada item dentro de `db.transaction` e só então marca o pedido como Recebido. Se qualquer item falhar, nada entra. O modo demonstração faz o mesmo com um instantâneo do estoque.

## D2. Itens em tabela própria

`pedido_compra_item` (peça, quantidade, custo unitário) permite somar o total, mostrar os itens e reaproveitar o vínculo com `peca`. O `GET` devolve o pedido completo pela função `atech_pedido_completo`.

## D3. Sugestão calculada, não guardada

A sugestão é calculada a cada abertura da página a partir do estoque e dos pedidos abertos: peça ativa com nível Baixo ou Esgotado que não está num pedido aberto; quantidade sugerida = 2 × mínimo − atual (pelo menos 1).

## D4. CNPJ

A aplicação valida os dígitos verificadores; o backend confere o tamanho (14 dígitos) e a unicidade. CNPJ vazio é aceito para fornecedores sem CNPJ.

## D5. Interface

A página tem quatro blocos: sugestões (botão "Usar no pedido" preenche a peça e a quantidade), novo pedido (linhas montadas antes de abrir), pedidos (Receber e Cancelar só em pedidos abertos) e fornecedores.
