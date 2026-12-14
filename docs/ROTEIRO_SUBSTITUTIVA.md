# Roteiro da substitutiva (segunda, 14/12/2026, 21h, sala 109, ≈ 14 minutos)

O pedido foi: **"Adicione 3 funcionalidades significativas no projeto, cada uma em uma change do OpenSpec, e apresente no dia da substitutiva."**

A entrega tem **6 changes**: 4 funcionalidades, o app instalável e um aplicativo nativo do cliente. As 5 primeiras estão no site publicado; o aplicativo nativo roda pelo Expo Go. Todas usam o backend real no Xano:

| Change no OpenSpec | O que entrega |
|---|---|
| `add-order-photos` | Fotos do equipamento por etapa; o cliente vê só as que a equipe liberar |
| `add-order-messages` | Conversa entre a equipe e o cliente dentro da ordem |
| `add-notification-center` | Sino de notificações para a equipe e para o cliente |
| `add-suppliers-purchasing` | Fornecedores, sugestão de reposição e pedidos de compra que dão entrada no estoque |
| `add-installable-app` | O sistema instalável no celular e no computador, como aplicativo |
| `add-mobile-client-app` | Aplicativo nativo do cliente (React Native com Expo): criar conta, ordens, orçamento, fotos, conversa, avaliação, avisos, cadastro de aparelhos, solicitação de serviço (loja ou motoboy) e assistente automático de dúvidas (ainda não arquivada) |

O roteiro da apresentação anterior continua em `ROTEIRO_APRESENTACAO.md`. Este roteiro trata só do que é novo.

**Slides:** https://claude.ai/artifact/St4LPQypqTUPsbrEmHKd9a (15 slides, com notas para quem fala; privados até serem compartilhados no Claude, e baixáveis em PowerPoint ou PDF).

## Preparação

### Na véspera (domingo, 13/12)

Faça tudo no **site publicado**, não no modo demonstração.

1. **Treinar o roteiro inteiro uma vez, cronometrado.** As 4 funcionalidades ainda não foram usadas com login no site de verdade, só no modo demonstração. Se algo falhar, ainda dá tempo de corrigir.
2. **Escolher a ordem da demonstração.** Ela precisa:
   - ser de um cliente de vitrine que tenha conta no portal;
   - estar atribuída ao técnico que você vai usar;
   - estar **Em reparo**, para o técnico poder concluí-la na parte 4.

   Anote o código da ordem (OS-…).
3. **Separar 2 fotos de um aparelho**, em JPG ou PNG de até 5 MB, sem dado pessoal à vista (nada de tela com nome, número ou etiqueta de cliente):
   - uma para mostrar ao cliente, por exemplo "Tela trincada na entrada";
   - outra interna, por exemplo "Placa com oxidação".
4. **Cadastrar 1 fornecedor fictício** em Compras, por exemplo "Distribuidora Centro (fictícia)". O CNPJ é opcional; se preencher, use um CNPJ fictício válido.
5. **Deixar uma peça abaixo do mínimo**, para a **Sugestão de reposição** ter o que mostrar. Confira em Estoque. Se nenhuma estiver abaixo, escolha a peça manualmente no pedido.
6. **Instalar o app no celular:**
   - **Android (Chrome):** botão **📲 Instalar app**.
   - **iPhone (Safari):** Compartilhar → **Adicionar à Tela de Início**.

   Ative o modo avião e abra o app para ver a página "Você está sem internet". Isso ainda não foi testado. Se não aparecer, pule essa parte na apresentação.
7. **Abrir o aplicativo nativo no celular.** Instale o **Expo Go**, rode `npx expo start` na pasta `mobile/` (veja `mobile/README.md`) e leia o QR code. Entre com a conta do **cliente** da ordem escolhida e confira se ele tem pelo menos 1 aparelho em **Meus aparelhos** (cadastre um se não tiver). Isso ainda não foi testado num celular nem com conta real; se não funcionar, use **Ver demonstração**.
8. **Limpar o sino.** Abra-o nas três contas e use **Marcar todas como lidas**, para que na hora só apareça o que for gerado ao vivo.

### No dia (10 minutos antes)

1. Abra https://assistencia-tech-2eyb.onrender.com para acordar o site. O primeiro acesso leva até 1 minuto.
2. Abra três janelas, cada uma com uma conta. Assim ninguém precisa sair e entrar de novo:

   | Janela | Conta |
   |---|---|
   | Normal | **Atendente** ou **administrador** |
   | Anônima | **Técnico** da ordem escolhida |
   | Outro navegador ou perfil | **Cliente** dono da ordem |

3. Deixe abertos, em cada janela, a ordem escolhida (equipe: `/admin/ordens/OS-…`; cliente: Minha conta → a ordem) e a página **Compras** na janela da atendente.
4. Em outras abas: os **slides** (link no topo deste roteiro, abertos no modo de apresentação), o **GitHub** do projeto e a pasta `openspec/changes/archive/` (as changes de `2026-12-09-…`).
5. Deixe o celular com o app instalado, a tela espelhada ou pronto para mostrar à turma.
6. No computador, deixe `npx expo start` rodando na pasta `mobile/` e o Expo Go aberto no celular, na mesma rede Wi-Fi.

> O Xano gratuito aceita 10 requisições a cada 20 segundos. Troque de tela sem pressa. Se aparecer "O serviço está indisponível no momento", espere 10 segundos e repita.

## Roteiro

| # | Tempo | O que mostrar | O que dizer |
|---|---|---|---|
| 1 | 1 min | **Abertura:** o slide do placar (3 pedidas → 6 entregues) e a tabela das 6 changes, no topo deste roteiro ou na pasta `openspec/changes/archive/` | "O pedido era 3 funcionalidades, cada uma numa change do OpenSpec. Entregamos o dobro: 4 funcionalidades, um app instalável e um aplicativo nativo para o cliente. São 6 changes, todas com o backend real no Xano." |
| 2 | 2 min | **Fotos.** Janela do **técnico** → ordem → **Fotos do equipamento** → **Anexar foto**: etapa *Entrada*, legenda, marcar **Mostrar ao cliente no portal**. Anexar a segunda foto (etapa *Diagnóstico*) **sem** marcar. Janela do **cliente** → recarregar a ordem → **Fotos do seu equipamento**: aparece só a primeira | "A foto protege a loja e o cliente: registra como o aparelho chegou. O cliente só vê o que a equipe liberar. As fotos ficam em armazenamento privado no Xano, e o link de cada uma expira em 1 hora. O técnico só anexa nas ordens dele, e o limite é de 10 fotos por ordem, até 5 MB cada." |
| 3 | 2 min | **Mensagens e sino.** **Cliente** → **Fale com a assistência** → "Tem previsão de quando fica pronto?" → **Enviar**. **Técnico**: o sino mostra **1** → clicar no aviso → abre a ordem e o aviso fica lido → responder em **Mensagens com o cliente**. **Cliente**: o sino acende com a resposta | "Antes, essa conversa ia pelo WhatsApp pessoal de alguém e se perdia. Agora fica registrada na ordem. Quem deve receber cada aviso é decidido no backend, e não no navegador: o cliente não consegue mandar aviso para quem quiser." |
| 4 | 1 min | **Aviso de status.** **Técnico** → muda o status da ordem de *Em reparo* para *Concluído*. **Cliente** → o sino mostra o aviso da mudança | "Os avisos cobrem o fluxo inteiro: mudança de status vai para o cliente, solicitação nova e decisão do orçamento vão para a equipe, estoque baixo vai para o balcão, avaliação vai para o administrador. O sino não fica consultando o servidor sem parar: atualiza ao abrir a página e ao clicar, por causa do limite de requisições do Xano gratuito." |
| 5 | 2 min | **Compras.** **Atendente** → **Compras** → **Sugestão de reposição** → **Usar no pedido** → escolher o fornecedor → **Custo unitário** → **Adicionar peça** → **Abrir pedido**. Em **Pedidos de compra** → **Receber**. Abrir **Estoque**: a quantidade subiu | "O sistema sugere o que repor: as peças abaixo do mínimo, sem contar o que já está a caminho. Ao receber, todas as peças entram no estoque de uma vez, ou nenhuma entra: o estoque nunca fica pela metade. Cada entrada fica registrada nas movimentações." |
| 6 | 1 min | **Cancelamento e permissão.** Abrir outro pedido → **Cancelar pedido** → informar o **Motivo**. Dizer, sem mostrar, que o técnico não vê Compras no menu | "Cancelar exige motivo, para ficar o histórico. Só a atendente e o administrador compram; o backend confere isso de novo, mesmo que alguém chame a API direto." |
| 7 | 3 min | **Apps no celular.** *(a) App instalável.* No celular: o ícone na tela inicial → abrir → tela cheia, sem barra do navegador. Se a véspera deu certo: modo avião → página "Você está sem internet". *(b) Aplicativo nativo do cliente.* Expo Go → **Minhas ordens** → abrir a ordem → fotos liberadas e a conversa da parte 3 → sino com os avisos → tocar num aviso abre a ordem. Voltar → **💬 Tirar dúvidas com o assistente** → tocar em "Tem orçamento para aprovar?" e em "Quando fica pronto?" → escrever "quero falar com um atendente". Voltar → **Solicitar serviço** → escolher o aparelho → descrever o problema → **Coleta por motoboy** → endereço fictício e período → **Enviar solicitação**: a ordem nova abre em *Solicitado*. Na janela da **atendente**, o sino mostra a solicitação nova | "Para a equipe, o site instalável basta: um só código e sempre atualizado. Para o cliente, fizemos também um aplicativo nativo em React Native. Ele usa os mesmos endpoints do portal no Xano, então as regras continuam no backend: só conta de cliente entra, e ele só vê as próprias ordens. O token fica no armazenamento seguro do aparelho. Pelo app, o cliente cria a conta, cadastra os aparelhos e pede o conserto, até com coleta por motoboy. O assistente responde na hora com os dados das ordens dele, sem IA e sem custo, e quando precisa de uma pessoa leva para a conversa da ordem com a equipe." |
| 8 | 2 min | **Como foi feito.** Abrir uma change arquivada, por exemplo `2026-12-09-add-suppliers-purchasing/`: `proposal.md` → `specs/…/spec.md` com os cenários → `tasks.md` com o registro de verificação. Depois, a spec principal nova, `openspec/specs/purchasing/spec.md`. Se der tempo: GitHub → **Actions** verde | "Cada funcionalidade começou como proposta no OpenSpec, com requisitos e cenários, antes do código. No fim, a change foi arquivada e os requisitos entraram nas specs principais. O registro diz o que foi testado e também o que não foi. São 513 testes automáticos no site, mais 11 no aplicativo, e 6 tabelas novas no Xano." |

## Se sobrar tempo

- **Segurança das fotos:** copiar o link de uma foto, explicar que ele expira em 1 hora e que uma foto não liberada não chega ao portal nem pela API.
- **Limite de fotos:** tentar anexar um arquivo que não é imagem, por exemplo um PDF renomeado para `.jpg`. O sistema confere o conteúdo, não só o nome, e recusa.
- **Fornecedor:** **Desativar** e **Ativar** um fornecedor; desativado, ele some da escolha no pedido.

## Divisão sugerida da fala

| Parte | Quem |
|---|---|
| 1 e 8 (abertura e OpenSpec) | Arthur |
| 2 a 4 (fotos, mensagens, sino) | Otávio |
| 5 a 7 (compras e apps) | Davi |

Ajustem como preferirem. Uma pessoa só fica com o computador e as outras falam, para a demonstração não parar.

## Plano de contingência

| Problema | O que fazer |
|---|---|
| Site demorando a abrir | Está acordando (até 1 minuto). Enquanto isso, mostre a parte 8 (OpenSpec) |
| "O serviço está indisponível no momento" | Limite do Xano gratuito: espere 10 segundos e repita |
| O sino não atualizou | Recarregue a página ou abra o sino de novo: ele não consulta o servidor sozinho |
| Foto não sobe | Confira se é JPG, PNG ou WEBP de até 5 MB e se a ordem não está cancelada |
| Sessão caiu | O site reiniciou: entre de novo |
| A solicitação pelo app dá erro | Mostre o fluxo no **Ver demonstração**, que tem as mesmas regras, e siga |
| O aplicativo nativo não abre no celular | Confira a mesma rede Wi-Fi ou rode `npx expo start --tunnel`. Se ainda não abrir, rode `npx expo start --web` e mostre no navegador, ou toque em **Ver demonstração** |
| Site fora do ar ou internet ruim | Rode localmente: `.venv\Scripts\reflex.exe run` (modo demonstração, com acesso rápido às contas Atendente, Técnico e Cliente). Os 5 fluxos funcionam igual, com dados fictícios |

## Perguntas prováveis

- **"Por que 6, se eram 3?"** Margem, caso alguma não fosse considerada significativa. O app instalável e o aplicativo nativo vieram depois, porque aproveitam o backend que já existe.
- **"Por que um app instalável e também um nativo?"** A equipe usa o sistema inteiro, e repetir tudo em outro código não compensa: o site instalável resolve. O cliente usa poucas telas, então um aplicativo nativo só para ele é pequeno, fica com cara de app de celular e não duplica regra nenhuma, porque chama os mesmos endpoints do portal.
- **"O assistente usa inteligência artificial?"** Não. Ele responde por regras, com os dados das ordens do cliente: andamento, orçamento, previsão, pagamento e como pedir conserto. Assim não tem custo por uso, nenhuma chave de API e nenhuma pergunta sai do celular. Quando não sabe, chama um atendente pela conversa da ordem. Uma IA seria o próximo passo.
- **"O aplicativo está na loja?"** Não. Ele abre pelo Expo Go, lendo um QR code. Publicar na Play Store ou na App Store exige conta de desenvolvedor paga e revisão da loja; seria o próximo passo.
- **"As notificações são em tempo real?"** Não de forma contínua: atualizam ao abrir a página e o sino. Consultar o servidor a cada poucos segundos estouraria o limite de 10 requisições a cada 20 segundos do Xano gratuito.
- **"O cliente consegue ver as fotos internas?"** Não. O filtro está no backend: o endpoint do portal só devolve fotos liberadas e confere que a ordem é do cliente do token.
- **"E se dois atendentes receberem o mesmo pedido?"** Só um pedido em aberto pode ser recebido, e a entrada no estoque roda numa transação no Xano. Quem tentar depois recebe a recusa "Só é possível receber um pedido em aberto". Dois cliques exatamente no mesmo instante não têm trava própria; seria uma melhoria futura.
- **"O que ficou de fora?"** O envio de e-mail (depende do SendGrid, previsto para depois desta entrega). O aplicativo nativo foi testado no navegador, no modo demonstração (11 testes automáticos e as telas conferidas), mas ainda não num celular nem com conta real. O teste completo das 4 funcionalidades com as contas reais no Xano foi feito pelo contrato da API (57 de 57 endpoints); o roteiro automático em `tools/verify_collab_live.py` está pronto, mas não foi rodado contra o Xano.
