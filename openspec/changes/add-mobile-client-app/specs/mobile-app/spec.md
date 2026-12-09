# Spec Delta

## ADDED Requirements

### Requirement: Sessão do cliente no aplicativo

O aplicativo SHALL permitir que um cliente entre com o e-mail e a senha da conta do portal. Contas que não são de cliente MUST ser recusadas com uma mensagem que indique o site. O token SHALL ficar no armazenamento seguro do aparelho, e a senha MUST NOT ser guardada. "Sair" e uma recusa do token pelo servidor SHALL apagar a sessão e voltar à tela de entrar.

#### Scenario: Cliente entra
- **WHEN** a cliente informa o e-mail e a senha corretos da conta do portal
- **THEN** o app abre "Minhas ordens" e, ao ser aberto de novo, continua conectado

#### Scenario: Conta da equipe
- **WHEN** um técnico tenta entrar pelo app
- **THEN** o app recusa a entrada e informa que a equipe usa o site

#### Scenario: Sessão expirada
- **WHEN** o servidor recusa o token salvo
- **THEN** o app apaga a sessão e volta à tela de entrar

### Requirement: Criação de conta pelo aplicativo

O aplicativo SHALL permitir que um cliente novo crie a conta com nome, CPF, e-mail, telefone e senha, usando o mesmo cadastro público do site. O app MUST conferir antes de enviar as mesmas regras do site (CPF válido, telefone com DDD, senha de 8 caracteres com letra e número, confirmação igual), e o perfil da conta MUST ser definido pelo servidor como cliente, sem escolha pelo app. Ao criar a conta, o cliente SHALL entrar direto em "Minhas ordens".

#### Scenario: Conta criada
- **WHEN** a pessoa preenche dados válidos e um CPF e e-mail ainda não cadastrados
- **THEN** a conta de cliente é criada e o app abre "Minhas ordens"

#### Scenario: Dados inválidos
- **WHEN** o CPF é inválido ou a senha não tem número
- **THEN** o app mostra o problema e não envia nada ao servidor

#### Scenario: CPF ou e-mail repetido
- **WHEN** já existe um cliente com o mesmo CPF ou e-mail
- **THEN** o app mostra a recusa do servidor e não cria a conta

### Requirement: Aparelhos e solicitação de serviço pelo aplicativo

O aplicativo SHALL permitir que o cliente cadastre os próprios aparelhos e peça atendimento para um deles, levando à loja ou com coleta por motoboy. O app MUST usar os mesmos endpoints do portal, em que o cliente vem do token e nunca da requisição. A ordem SHALL nascer em "Solicitado". Os aparelhos MUST ser buscados só quando o cliente abre essas telas.

#### Scenario: Cadastrar aparelho
- **WHEN** o cliente escolhe o tipo e informa marca e modelo
- **THEN** o aparelho aparece em "Meus aparelhos", com o botão para solicitar serviço

#### Scenario: Pedir coleta por motoboy
- **WHEN** o cliente escolhe a coleta por motoboy sem informar o endereço
- **THEN** o app pede o endereço e não envia a solicitação; com endereço de até 200 caracteres e período (manhã, tarde ou noite), o pedido segue

#### Scenario: Solicitação enviada
- **WHEN** o cliente envia a solicitação com dados válidos
- **THEN** a ordem é criada em "Solicitado", a equipe recebe o aviso e o app abre a ordem nova

### Requirement: Assistente automático

O aplicativo SHALL ter um assistente que responde por regras, sem IA e sem chave de API, com as ordens do próprio cliente: andamento, orçamentos, previsão, pagamento e como pedir conserto. As respostas MUST trazer botões para abrir a ordem citada ou ir para a solicitação. Pedidos de atendente SHALL ser encaminhados à conversa da ordem. O assistente MUST NOT inventar dados da loja, como endereço ou horário.

#### Scenario: Orçamento esperando
- **WHEN** o cliente pergunta se tem orçamento para aprovar e uma ordem está aguardando aprovação
- **THEN** o assistente mostra o código e o valor e oferece abrir a ordem

#### Scenario: Pedir um atendente
- **WHEN** o cliente escreve que quer falar com um atendente
- **THEN** o assistente explica que a conversa com a equipe fica na ordem e oferece abrir as ordens em andamento

#### Scenario: Pergunta desconhecida
- **WHEN** o assistente não reconhece a pergunta
- **THEN** ele diz o que sabe responder e oferece chamar um atendente

### Requirement: Ordens do cliente

O aplicativo SHALL listar as ordens do cliente com código, aparelho, situação e previsão de entrega, e mostrar o detalhe de cada uma: problema relatado, diagnóstico, itens e total do orçamento e linha do tempo. Os dados MUST vir do backend a cada abertura ou atualização, que decide quais ordens pertencem ao cliente.

#### Scenario: Lista de ordens
- **WHEN** a cliente abre o app
- **THEN** vê as próprias ordens, da mais recente para a mais antiga, com a situação de cada uma

#### Scenario: Atualizar
- **WHEN** a cliente puxa a lista para baixo
- **THEN** o app busca as ordens de novo no servidor

### Requirement: Orçamento, fotos, conversa e avaliação pelo aplicativo

No detalhe de uma ordem em "Aguardando aprovação", o aplicativo SHALL permitir aprovar ou recusar o orçamento; recusar MUST exigir um motivo. O aplicativo SHALL mostrar somente as fotos que o backend devolver ao cliente, permitir conversar com a assistência (exceto em ordem cancelada) e avaliar de 0 a 10 uma ordem entregue ainda não avaliada. Erros de regra SHALL ser mostrados com a mensagem do servidor.

#### Scenario: Aprovar o orçamento
- **WHEN** a cliente toca em "Aprovar orçamento" numa ordem aguardando aprovação
- **THEN** a ordem passa para "Em reparo" e a tela é atualizada

#### Scenario: Recusar sem motivo
- **WHEN** a cliente tenta recusar o orçamento sem escrever o motivo
- **THEN** o app não envia e pede o motivo

#### Scenario: Conversa
- **WHEN** a cliente envia uma mensagem pela ordem
- **THEN** a mensagem aparece na conversa e a equipe é avisada pelo backend

### Requirement: Avisos no aplicativo

O aplicativo SHALL mostrar os avisos da conta com o número de não lidos, abrir a ordem a que o aviso se refere marcando-o como lido e marcar todos como lidos. Os avisos SHALL ser buscados ao abrir a tela e ao atualizar, sem consultas periódicas ao servidor.

#### Scenario: Abrir um aviso
- **WHEN** a cliente toca no aviso "Nova mensagem na OS-2026-00125"
- **THEN** o app abre essa ordem e o aviso deixa de contar como não lido

### Requirement: Modo demonstração do aplicativo

O aplicativo SHALL oferecer, na tela de entrar, um modo demonstração com uma cliente e ordens fictícias em memória, com as mesmas operações da conta real. No modo demonstração, nenhum dado MUST ser enviado ao servidor.

#### Scenario: Apresentar sem internet
- **WHEN** alguém toca em "Ver demonstração" sem conexão
- **THEN** o app mostra as ordens fictícias e permite aprovar orçamento, conversar e avaliar
