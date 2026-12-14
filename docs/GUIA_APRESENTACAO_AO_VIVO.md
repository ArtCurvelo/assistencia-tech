# Guia da apresentação ao vivo (substitutiva, 14/12/2026, 21h, sala 109)

A apresentação é presencial e **sem slides**: o professor quer ver o sistema funcionando. Este guia tem quatro partes:

1. **O sistema em 1 minuto**: o que dizer se ele perguntar "o que é isso?".
2. **Roteiro ao vivo**: o que clicar, em que ordem, e o que falar.
3. **Explicação do zero**: cada peça do sistema, para responder qualquer pergunta.
4. **Perguntas prováveis**: com a resposta pronta.

Leia a parte 1 e a parte 2 até saber de cor. A parte 3 e a parte 4 são para consultar e estudar.

---

## Parte 1 — O sistema em 1 minuto

> "O Assistência TECH é o sistema de uma assistência técnica de computadores, celulares e consoles. Ele cobre o atendimento inteiro: o cliente pede o conserto, a loja registra o aparelho, o técnico faz o diagnóstico e o orçamento, o cliente aprova pelo portal, o técnico conserta, a loja recebe e entrega com garantia de 90 dias.
>
> Tem quatro perfis: **administrador**, **atendente**, **técnico** e **cliente**. Cada um vê e faz só o que pode.
>
> O site é feito em **Python com Reflex**, publicado no **Render**. Os dados ficam no **Xano**, que é o nosso backend e banco de dados. Para o cliente tem também um **aplicativo de celular** em React Native.
>
> Na substitutiva o pedido era 3 funcionalidades novas, cada uma numa change do OpenSpec. Nós entregamos **6**: fotos do aparelho, conversa dentro da ordem, central de notificações, fornecedores e compras, o site instalável como app e o aplicativo nativo do cliente."

O caminho de uma ordem de serviço (decore, porque tudo gira em torno dele):

```
Solicitado → Recebido → Em análise → Aguardando aprovação → Em reparo → Concluído → Entregue
     (qualquer etapa até "Em reparo" pode ir para Cancelado; uma ordem cancelada ainda é "Entregue" quando o aparelho volta ao cliente)
```

- **Solicitado:** o cliente pediu pelo portal ou pelo app, e o aparelho ainda não chegou.
- **Recebido:** o aparelho está na loja.
- **Em análise:** o técnico está diagnosticando.
- **Aguardando aprovação:** o orçamento foi enviado e espera o cliente.
- **Em reparo:** o cliente aprovou.
- **Concluído:** o conserto acabou e o aparelho espera a retirada.
- **Entregue:** o cliente retirou, com tudo pago, e a garantia começa.

---

## Parte 2 — Roteiro ao vivo (≈ 14 minutos)

### Preparação (faça antes de entrar na sala)

1. **Acorde o site 15 minutos antes:** abra https://assistencia-tech-2eyb.onrender.com. O primeiro acesso demora até 1 minuto (plano gratuito do Render).
2. **Abra três janelas, cada uma com uma conta**, para ninguém precisar sair e entrar:

   | Janela | Conta |
   |---|---|
   | Normal | **Atendente** ou **Administrador** |
   | Anônima | **Técnico** |
   | Outro navegador (ou perfil) | **Cliente** |

3. **Escolha uma ordem de vitrine** do cliente, atribuída ao técnico, em **Em reparo**. Anote o código (OS-…).
4. **Separe 2 fotos** de um aparelho (JPG ou PNG, até 5 MB, sem nome ou dado pessoal à vista).
5. **Limpe o sino** nas três contas (**Marcar todas como lidas**), para aparecer só o que for gerado ao vivo.
6. **Celular:** o site instalado na tela inicial e o aplicativo nativo aberto pelo Expo Go (`npx expo start` na pasta `mobile/`, mesma rede Wi-Fi).
7. **Plano B pronto:** no computador, a pasta do projeto aberta. Se a internet cair, rode `.venv\Scripts\reflex.exe run` (modo demonstração, com botões de acesso rápido às contas).

> **Regra de ouro:** o Xano gratuito aceita 10 pedidos a cada 20 segundos. **Troque de tela com calma.** Se aparecer "O serviço está indisponível no momento", espere 10 segundos e repita. Isso não é erro do sistema; é o limite do plano.

### A sequência

Uma pessoa fica no computador; as outras falam. Assim a demonstração não para.

| # | Tempo | O que fazer | O que dizer |
|---|---|---|---|
| 1 | 1 min | **Abertura, sem slide.** Diga o placar em voz alta e mostre no computador a pasta `openspec/changes/archive/` com as changes de `2026-12-09-…` e `openspec/changes/add-mobile-client-app` | "O pedido era 3 funcionalidades, cada uma numa change do OpenSpec. Entregamos 6, todas usando o backend real no Xano. Vou mostrar funcionando." |
| 2 | 1 min | **Visão rápida do sistema** (janela do administrador): **Painel** → os números e o "Precisa de atenção" → **Ordens de serviço** → clique num atalho de status (ex.: "Em reparo") → **✕ Limpar filtros** | "Esse é o painel da loja. Ele mostra o que precisa de atenção agora. Na lista, os atalhos por status filtram na hora e mostram quantas ordens tem em cada etapa." |
| 3 | 2 min | **Fotos.** Janela do **técnico** → ordem → **Fotos do equipamento** → **Anexar foto**: etapa *Entrada*, legenda, marque **Mostrar ao cliente no portal**. Anexe a segunda (etapa *Diagnóstico*) **sem** marcar. Janela do **cliente** → recarregue a ordem → **Fotos do seu equipamento**: só a primeira aparece | "A foto protege a loja e o cliente: registra como o aparelho chegou. O cliente só vê o que a equipe liberar, e esse filtro é feito no backend, não na tela. O link de cada foto expira em 1 hora." |
| 4 | 2 min | **Conversa e sino.** **Cliente** → **Fale com a assistência** → "Tem previsão de quando fica pronto?" → **Enviar**. **Técnico**: o sino mostra **1** → clique no aviso → abre a ordem → responda em **Mensagens com o cliente**. **Cliente**: o sino acende com a resposta | "Antes essa conversa ia pelo WhatsApp de alguém e se perdia. Agora fica registrada na ordem. Quem recebe cada aviso é decidido pelo backend: o cliente não consegue mandar aviso para quem quiser." |
| 5 | 1 min | **Aviso de status.** **Técnico** → muda a ordem de *Em reparo* para *Concluído*. **Cliente** → sino com o aviso | "Toda mudança de status avisa o cliente. A equipe recebe aviso de pedido novo, de orçamento aprovado ou recusado e de estoque baixo." |
| 6 | 2 min | **Compras.** **Atendente** → **Compras** → **Sugestão de reposição** → **Usar no pedido** → fornecedor → custo → **Adicionar peça** → **Abrir pedido**. Em **Pedidos de compra** → **Receber**. Abra **Estoque**: a quantidade subiu | "O sistema sugere o que repor: as peças abaixo do mínimo que ainda não estão a caminho. Ao receber, todas as peças entram de uma vez ou nenhuma entra. O estoque nunca fica pela metade." |
| 7 | 3 min | **Celular.** *(a)* Ícone do site na tela inicial → abre em tela cheia, como app. *(b)* Aplicativo nativo (Expo Go) → **Minhas ordens** → a ordem com a foto e a conversa → sino → **💬 Tirar dúvidas com o assistente** → "Quando fica pronto?" → **Solicitar serviço** → aparelho → problema → **Coleta por motoboy** → endereço fictício → **Enviar**. Na janela da **atendente**, o sino mostra o pedido novo | "Para a equipe, o site instalável basta. Para o cliente, fizemos um aplicativo nativo. Ele usa os mesmos endpoints do portal, então as regras continuam no backend: só conta de cliente entra, e ele só vê as próprias ordens." |
| 8 | 2 min | **Como foi feito.** Abra `openspec/changes/archive/2026-12-09-add-suppliers-purchasing/`: `proposal.md` → `specs/…/spec.md` (cenários) → `tasks.md` (o que foi testado). Depois, GitHub → **Actions** com os testes verdes | "Cada funcionalidade começou como proposta no OpenSpec, com requisitos e cenários, antes do código. No fim a change é arquivada e os requisitos viram a especificação oficial. A cada envio ao GitHub rodam 517 testes no site e o deploy é automático." |

**Se sobrar tempo**, mostre uma destas:
- **Permissão:** na janela do técnico, o menu não tem **Compras**. Abra a ordem de outro técnico: os botões de edição somem.
- **Regra de negócio:** tente mudar uma ordem *Concluída* para *Entregue* com saldo a pagar. O sistema recusa até registrar o pagamento.
- **LGPD:** no portal do cliente, **⬇ Baixar meus dados (JSON)**.

### Plano de contingência

| Problema | O que fazer |
|---|---|
| Site demorando | Está acordando. Enquanto isso, mostre a parte 8 (OpenSpec e GitHub) |
| "O serviço está indisponível no momento" | Limite do Xano: espere 10 s e repita |
| Sino não atualizou | Recarregue a página ou abra o sino de novo (ele não fica consultando sozinho) |
| Sessão caiu | O servidor reiniciou: entre de novo |
| App nativo não abre | Mesma rede Wi-Fi; ou `npx expo start --tunnel`; ou toque em **Ver demonstração** no app |
| Internet caiu | `.venv\Scripts\reflex.exe run` no computador: modo demonstração, tudo funciona com dados fictícios |

---

## Parte 3 — Explicação do zero

### 3.1 As peças e quem conversa com quem

```
 Navegador / celular
        │  (HTTPS e WebSocket)
        ▼
 Site Reflex no Render  ── Python: telas, regras, sessão
        │  (HTTPS, com o token do usuário)
        ▼
 Xano  ── API (endpoints) + banco de dados (tabelas)

 Aplicativo nativo (celular) ──(HTTPS, token do cliente)──► Xano (os mesmos endpoints do portal)
```

- **Reflex**: framework que permite fazer o site inteiro em Python, inclusive as telas. Por baixo ele gera um site React. O navegador e o servidor conversam por **WebSocket**, uma conexão que fica aberta, então um clique chega ao servidor na hora, sem recarregar a página.
- **Render**: o serviço que hospeda o site. Plano gratuito: ele "dorme" quando ninguém usa e demora até 1 minuto para acordar. Cada envio ao `main` no GitHub faz o Render construir uma imagem **Docker** nova e publicar sozinho.
- **Xano**: backend "no-code/low-code". Lá ficam as **tabelas** (o banco de dados) e os **endpoints** (os endereços da API que o site chama, como `GET /os_servicos`). A lógica dos endpoints é escrita em **XanoScript**.
- **Token**: quando alguém faz login, o Xano devolve um token. O site guarda esse token **no servidor**, nunca no navegador, e o manda em toda chamada. É assim que o Xano sabe quem está pedindo e o que essa pessoa pode ver.
- **Aplicativo nativo**: feito em **React Native com Expo**. Fala direto com o Xano, usando os mesmos endpoints do portal do cliente. O token fica no **armazenamento seguro** do celular.

### 3.2 Como o código do site é organizado (camadas)

| Pasta | Para que serve | Exemplo |
|---|---|---|
| `pages/`, `components/` | As telas. Não têm regra de negócio | `pages/orders.py` é a lista de ordens |
| `state/` | O "cérebro" de cada tela: guarda o que está na tela e reage aos cliques | `state/orders.py` filtra a lista |
| `presenters.py` | Formata para exibir: R$, CPF mascarado, datas | `R$ 1.234,56` |
| `services/` | Orquestra uma operação: confere permissão, aplica a regra, grava | `services/orders.py` |
| `domain/` | As **regras de negócio puras**: status, permissões, garantia, senhas | `domain/order_workflow.py` |
| `models/` | As entidades (cliente, ordem, peça), validadas com Pydantic | `models/entities.py` |
| `data/` | Onde os dados moram: `data/xano/` (o real) e `data/demo/` (o de demonstração, em memória) | |

**Por que separar assim?** As regras em `domain/` não sabem se os dados vêm do Xano ou da demonstração, nem que existe um site. Por isso dá para testar tudo sem navegador e sem internet, e o modo demonstração se comporta igual ao real.

**Regras nos dois lados.** As regras importantes estão no Python **e** no Xano. O Python dá a resposta rápida e a mensagem clara. O Xano é a barreira final: quem tentar chamar a API direto, sem passar pelo site, recebe a mesma recusa.

### 3.3 Os perfis

| Perfil | O que faz |
|---|---|
| **Administrador** | Tudo, mais colaboradores (contas da equipe) e relatórios |
| **Atendente** | Balcão: clientes, aparelhos, abrir ordens, pagamentos, estoque, compras |
| **Técnico** | Só as **próprias** ordens: diagnóstico, orçamento, fotos, status técnico. Consulta as dos outros sem editar |
| **Cliente** | O portal: as próprias ordens, aprovar ou recusar o orçamento, conversar, avaliar, pedir conserto, LGPD |

Ninguém escolhe o próprio perfil ao se cadastrar: o cadastro público só cria **cliente**. Contas da equipe só o administrador cria.

### 3.4 As 6 entregas da substitutiva

**1. Fotos do equipamento (`add-order-photos`)**
- **O que é:** a equipe anexa fotos à ordem, por etapa (Entrada, Diagnóstico, Reparo, Entrega), com legenda.
- **Regras:**
  - até 10 fotos por ordem e 5 MB por foto;
  - só JPG, PNG ou WEBP, e o sistema confere o conteúdo do arquivo, não só o nome;
  - não dá para anexar em ordem cancelada;
  - o técnico só anexa nas ordens dele;
  - só quem enviou ou o administrador pode apagar.
- **Privacidade:** cada foto tem a marcação "Mostrar ao cliente". O endpoint do portal **só devolve as fotos marcadas** e confere que a ordem é do cliente do token. As fotos ficam em armazenamento privado do Xano, e o link expira em 1 hora.
- **Por quê:** protege a loja ("o aparelho já chegou trincado") e dá transparência ao cliente.

**2. Conversa na ordem (`add-order-messages`)**
- **O que é:** chat entre o cliente e a equipe dentro de cada ordem.
- **Regras:**
  - mensagem vazia não vai;
  - existe um limite de tamanho;
  - ordem cancelada não recebe mensagem do cliente ("fale com a assistência pelo telefone").
- **Por quê:** o histórico fica com a ordem, e não espalhado no WhatsApp de alguém.

**3. Central de notificações (`add-notification-center`)**
- **O que é:** o sino 🔔 no topo, para a equipe e para o cliente.
- **Quem recebe o quê:**
  - o cliente recebe as mudanças de status e as mensagens da equipe;
  - a equipe recebe pedido novo pelo portal, orçamento aprovado ou recusado, mensagem do cliente e estoque baixo;
  - o administrador recebe as avaliações.
- **Detalhe técnico:** **quem recebe é decidido no backend**, não na tela. O sino **não fica perguntando ao servidor** a cada segundo, por causa do limite do Xano. Ele atualiza ao abrir a página e ao clicar.

**4. Fornecedores e compras (`add-suppliers-purchasing`)**
- **O que é:** cadastro de fornecedores, sugestão de reposição e pedidos de compra.
- **Sugestão de reposição:** peças ativas no mínimo ou abaixo dele que ainda não estão num pedido aberto. A quantidade sugerida leva a peça ao **dobro do mínimo**.
- **Receber o pedido:** é uma **transação**, ou seja, todas as peças entram no estoque de uma vez, ou nenhuma entra. Cada entrada vira uma movimentação registrada.
- **Cancelar:** exige motivo e não mexe no estoque.
- **Permissão:** só atendente e administrador. O técnico nem vê o menu, e o backend confere de novo.

**5. Site instalável (`add-installable-app`, PWA)**
- **O que é:** o próprio site pode ser instalado no celular ou no computador e abre em tela cheia, com ícone, como um app.
- **Como:** um arquivo **manifest** (nome, ícone, cores) e um **service worker** (um script que o navegador roda em segundo plano e que mostra a página "Você está sem internet" quando a rede cai).
- **Por quê:** a equipe tem um "app" sem precisar de outro código.

**6. Aplicativo nativo do cliente (`add-mobile-client-app`)**
- **O que é:** app de celular em **React Native com Expo**.
- **O que o cliente faz nele:**
  - criar conta;
  - ver as ordens, as fotos liberadas e a conversa;
  - aprovar ou recusar o orçamento;
  - avaliar;
  - ver os avisos do sino;
  - cadastrar aparelhos;
  - pedir conserto, levando à loja ou com coleta por motoboy;
  - tirar dúvidas com o assistente automático.
- **Assistente:** responde **por regras**, sem inteligência artificial, usando os dados das ordens do cliente (andamento, orçamento, previsão, pagamento). Quando não entende, leva para a conversa com a equipe.
- **Segurança:** só conta de **cliente** entra (a equipe usa o site). O token fica no armazenamento seguro do celular.
- **Como roda:** pelo **Expo Go**, lendo um QR code. Não está na Play Store ou App Store.

### 3.5 O que já existia antes (pode cair pergunta)

- **Orçamento aprovado pelo cliente:** só o perfil cliente aprova; nem o administrador aprova no lugar dele.
- **Estoque:** a peça usada no orçamento sai do estoque na hora, na mesma transação. Se o item sai do orçamento, a peça volta.
- **Pagamentos e entrega:** não dá para entregar com saldo a pagar.
- **Prazo e garantia:** toda ordem tem previsão de entrega (padrão de 7 dias). A garantia é de 90 dias após a entrega (Código de Defesa do Consumidor, art. 26, II), e a ordem em garantia não é cobrada.
- **Comprovante com QR code:** o QR abre a consulta pública, que mostra o andamento sem nome, CPF nem valores.
- **Avaliação e NPS:** nota de 0 a 10, uma por ordem entregue. O NPS é o percentual de promotores (notas 9 e 10) menos o de detratores (0 a 6).
- **LGPD:** o cliente baixa todos os dados (JSON) e pode excluir a conta. Nome, CPF, e-mail e telefone são **anonimizados**, e as ordens ficam (obrigação legal), sem identificar a pessoa.
- **Quadro (Kanban):** as ordens em colunas por status.
- **Relatórios:** por período, com recebimentos, produção por técnico, NPS, evolução mensal, CSV e PDF.

### 3.6 Qualidade e processo

- **OpenSpec:** antes do código, cada mudança vira uma pasta em `openspec/changes/` com:
  - `proposal.md`: por que e o quê;
  - `design.md`: decisões;
  - `specs/`: requisitos com cenários "Dado / Quando / Então";
  - `tasks.md`: passos e o registro do que foi testado.

  Quando termina, a change vai para `archive/` e os requisitos entram em `openspec/specs/`, a especificação oficial.
- **Testes:**
  - **517 testes automáticos** no site (pytest) e **11** no aplicativo;
  - testam as regras, as telas e o contrato com o Xano.
- **GitHub Actions (CI):** a cada envio rodam:
  - os testes;
  - a conferência do contrato com o Xano;
  - a validação do OpenSpec;
  - um teste ponta a ponta num navegador de verdade.
- **Deploy automático:** passou no `main`, o Render publica sozinho.

### 3.7 O que melhoramos hoje (se perguntarem "o que mudou desde a última vez?")

- **Velocidade:**
  - o site reaproveita a conexão com o Xano e busca as listas em paralelo;
  - abrir uma ordem gasta menos chamadas;
  - as listas que mudam pouco ficam guardadas por 60 segundos.
- **"Carregando…":** a tela da ordem não mostra mais o falso "não encontrada" enquanto busca os dados.
- **Painel:** os números grandes não estouram mais o cartão.
- **Listas:** contagem ("Mostrando 3 de 28 ordens"), **Limpar filtros**, atalhos por status, e os filtros alinhados numa linha.
- **Revisão de textos:** erros de digitação e de concordância corrigidos.

### 3.8 Glossário rápido

| Termo | Em uma frase |
|---|---|
| **Backend** | A parte que fica no servidor: guarda os dados e aplica as regras |
| **Frontend** | A parte que a pessoa vê e clica |
| **API / endpoint** | Um "endereço" que o site chama para ler ou gravar algo, como `GET /os_servicos` |
| **Token** | O "crachá" que o Xano dá no login; vai em toda chamada |
| **WebSocket** | Uma conexão que fica aberta entre o navegador e o servidor |
| **Transação** | Um conjunto de gravações que acontece inteiro ou não acontece |
| **PWA** | Site que pode ser instalado como aplicativo |
| **React Native / Expo** | Ferramenta para fazer app de celular em JavaScript; o Expo Go roda o app sem publicar na loja |
| **Docker** | Um "pacote" com o sistema e tudo o que ele precisa para rodar igual em qualquer servidor |
| **CI** | Integração contínua: testes automáticos a cada envio |
| **Cache** | Guardar uma resposta por um tempo, para não perguntar de novo ao servidor |
| **Rate limit** | Limite de pedidos por tempo (no Xano gratuito, 10 a cada 20 s) |
| **NPS** | Medida de satisfação: % de notas 9 e 10 menos % de notas de 0 a 6 |
| **LGPD** | Lei Geral de Proteção de Dados (Lei 13.709/2018) |

---

## Parte 4 — Perguntas prováveis

**Sobre o pedido da substitutiva**
- **"Por que 6, se eram 3?"** Margem de segurança, caso alguma não fosse considerada significativa. O site instalável e o aplicativo vieram depois porque aproveitam o backend que já existia.
- **"Qual é a mais importante?"** Compras: fecha o ciclo do estoque (a peça sai no orçamento, e a compra repõe com sugestão automática). E as fotos: resolvem um problema real de disputa com o cliente.

**Sobre como funciona**
- **"Onde ficam os dados?"** No Xano, num banco de dados com tabelas como cliente, item_cliente (aparelhos), os_servicos (ordens), pagamento, peca e movimento_estoque, mais as tabelas novas das fotos, mensagens, notificações e compras.
- **"O que acontece quando eu clico num botão?"**
  1. O clique vai pelo WebSocket ao servidor Reflex.
  2. O `state` chama o `service`.
  3. O `service` confere a permissão e a regra em `domain/`.
  4. O `service` chama o Xano com o token do usuário.
  5. O Xano confere de novo e grava.
  6. A tela recebe o resultado.
- **"E se alguém chamar a API direto, sem o site?"** O Xano confere o token e o perfil em todo endpoint. As regras estão lá também, então a pessoa recebe a mesma recusa.
- **"Por que o site às vezes demora?"** Por dois motivos:
  - o Render gratuito "dorme" e leva até 1 minuto para acordar;
  - o Xano gratuito aceita 10 pedidos a cada 20 segundos.

  Para isso:
  - o site guarda leituras por alguns segundos;
  - busca em paralelo;
  - reaproveita a conexão;
  - espaça os pedidos sozinho.

  Num plano pago, essa espera some.
- **"As notificações são em tempo real?"** Quase: elas atualizam ao abrir a página e ao clicar no sino. Ficar perguntando a cada segundo estouraria o limite do Xano.
- **"O cliente consegue ver as fotos internas ou as ordens de outro cliente?"** Não. O filtro é no backend: o endpoint do portal só devolve as fotos liberadas e só as ordens do cliente dono do token.
- **"Como vocês garantem que o estoque não fica errado?"** Entradas e saídas são transações no Xano e cada uma vira uma movimentação registrada. A quantidade não é editável à mão; só muda por entrada, compra ou orçamento.

**Sobre segurança e LGPD**
- **"Onde fica a senha?"**
  - O Xano guarda a senha com hash; ninguém consegue lê-la de volta.
  - O site nunca guarda senha.
  - Depois de várias tentativas erradas, o login fica bloqueado por um tempo.
  - A sessão expira por inatividade.
- **"E o CPF?"** No portal e no comprovante ele aparece mascarado (`***.***.***-25`). A consulta pública não mostra nenhum dado pessoal.
- **"Como funciona a exclusão de conta?"** O titular pede e confirma com a senha. Nome, CPF, e-mail e telefone viram dados anônimos e o login é desativado. As ordens ficam porque a loja precisa guardá-las por obrigação legal, mas sem identificar a pessoa. Não dá para excluir com ordem em andamento.

**Sobre o processo e o grupo**
- **"O que é OpenSpec e por que usar?"** É um jeito de escrever a especificação antes do código: proposta, requisitos com cenários, tarefas. Assim o grupo combina o que vai ser feito antes de fazer, e fica registrado o que foi testado e o que não foi.
- **"Vocês usaram inteligência artificial?"** Responda com honestidade e com segurança. Usamos IA como ferramenta de apoio para escrever código e documentação. As decisões foram nossas: o que entra, as regras do negócio e a revisão de cada incremento. Os 517 testes automáticos garantem que o que foi feito funciona. Saber explicar cada parte, como neste guia, mostra que o sistema é entendido por nós.
- **"Quem fez o quê?"** Combinem isso entre vocês antes de entrar. A divisão da fala sugerida no roteiro é: Arthur na abertura e no OpenSpec, Otávio em fotos, mensagens e sino, Davi em compras e apps.

**Sobre limites (seja honesto, isso conta a favor)**
- **"O que ficou de fora?"**
  - **E-mail:** o envio de e-mail não está ativo.
  - **Loja de aplicativos:** o app não está publicado (exige conta paga e revisão).
  - **Testes do aplicativo:** foram no navegador e no modo demonstração, e não num celular com conta real.
  - **Sino:** não é em tempo real contínuo.
- **"O que vocês fariam a seguir?"**
  - Notificação push no celular.
  - E-mail de aviso.
  - Publicar o app na loja.
  - Um assistente com IA.
  - Plano pago do Xano para tirar o limite de velocidade.
