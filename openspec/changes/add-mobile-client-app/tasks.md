# Tasks

## 1. Projeto

- [x] 1.1 Projeto Expo com TypeScript em `mobile/`, navegação e tema da marca.
- [x] 1.2 Cliente da API do Xano em `src/api/` com conversão das respostas e tratamento de erros; sessão no armazenamento seguro.
- [x] 1.3 Fonte de dados de demonstração com as mesmas operações.

## 2. Telas

- [x] 2.1 Entrar (conta de cliente ou modo demonstração) e sair.
- [x] 2.2 Minhas ordens com situação, aparelho e previsão; puxar para atualizar.
- [x] 2.3 Detalhe: aparelho, linha do tempo, orçamento com aprovar ou recusar com motivo, fotos, conversa e avaliação.
- [x] 2.4 Avisos com contador, abrir a ordem do aviso e marcar todas como lidas.
- [x] 2.5 Criar conta pelo app com o cadastro público do site e as mesmas regras de CPF, telefone e senha.
- [x] 2.6 Meus aparelhos (listar e cadastrar) e solicitar serviço com levar à loja ou coleta por motoboy.
- [x] 2.7 Assistente automático com respostas sobre as ordens do cliente e encaminhamento ao atendente.

## 3. Verificação

- [x] 3.1 `tsc --noEmit`, testes da conversão das respostas, telas conferidas no navegador no modo demonstração, `openspec validate --strict`.
- [ ] 3.2 Abrir no celular pelo Expo Go, criar uma conta e entrar com uma conta de cliente real. Pendente: depende do aparelho e da senha do usuário.

## Registro de verificação (2026-12-09)

- **Tipos:** `npm run typecheck` sem erros.
- **Testes:** `npm test`, 7 de 7 (conversão das respostas do Xano com addons, página de avisos, código da ordem no horário de Brasília, regras do modo demonstração).
- **Navegador (modo demonstração, 375×812):** entrar vazio é recusado; lista com 4 ordens e sino com 2; recusar sem motivo é bloqueado com o aviso no próprio orçamento; aprovar muda para Em reparo e atualiza a linha do tempo; mensagem enviada aparece e o campo é limpo; abrir um aviso leva à ordem certa e o sino cai para 1; avaliar com 10 mostra "Sua avaliação"; Sair volta à tela de entrar; nenhum erro no console.
- **Não verificado:** entrada com conta real no Xano e uso no celular pelo Expo Go (exigem a senha de uma conta de cliente e o aparelho).

### Criação de conta (2026-12-09)

- **Testes:** `npm test`, 8 de 8 (novo: CPF, telefone, senha e confirmação com as regras do site).
- **Navegador (375×812):** "Criar conta" na tela de entrar abre o cadastro; CPF 111.111.111-11 é recusado; senha sem número é recusada; nenhuma chamada ao Xano com dados inválidos; "Já tenho conta" volta; nenhum erro no console.
- **Não verificado:** a criação de uma conta real no Xano, para não deixar cadastro de teste no banco. O endpoint `auth/signup_cliente` é o mesmo que o site já usa.

### Aparelhos, solicitação e assistente (2026-12-09)

- **Testes:** `npm test`, 11 de 11 (novos: regras de aparelho e solicitação, conversão do aparelho do Xano, cadastro e solicitação no modo demonstração, respostas do assistente).
- **Navegador (modo demonstração, 375×812):** "Solicitar serviço", "Meus aparelhos" e o assistente aparecem em "Minhas ordens"; salvar sem tipo é recusado; o aparelho cadastrado aparece com o botão de solicitar; coleta por motoboy sem endereço é recusada; a solicitação cria a OS em "Solicitado" e abre a ordem com a coleta na linha do tempo; o assistente mostra o orçamento de R$ 600,00 com o botão que abre a ordem certa e encaminha o pedido de atendente; nenhum erro no console.
- **Não verificado:** cadastro de aparelho e solicitação com conta real no Xano, para não criar dados de teste no banco. Os endpoints `portal/equipamentos` e `portal/solicitacao` são os mesmos que o site já usa.
