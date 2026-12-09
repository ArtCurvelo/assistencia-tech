# Design: Aplicativo nativo do cliente

## D1. Nativo só para o cliente, ao lado do app instalável

O app instalável continua sendo o jeito de usar o sistema inteiro no celular, para a equipe e para o cliente. O app nativo não substitui: cobre só a jornada do cliente, que é curta e acontece no celular, com telas próprias para toque, a sessão no cofre do aparelho e espaço para push e câmera. Telas da equipe ficariam grandes demais para o prazo e já funcionam no app instalável.

## D2. Expo, React Native e TypeScript

Expo permite abrir o app no celular pelo Expo Go, sem Android SDK nem Xcode, o que cabe no computador do projeto e na apresentação. TypeScript pega erros de contrato antes de rodar. O projeto fica em `mobile/`, sem misturar dependências com a aplicação Reflex.

## D3. Mesmos endpoints do portal, regras no backend

O app chama os endpoints do portal que o site já usa. Quem pode ver cada ordem, quais fotos aparecem, quando o orçamento pode ser decidido e quem recebe cada aviso continuam sendo decididos no Xano; o app só mostra o resultado e as mensagens de erro do servidor. A camada `src/api/` converte as respostas do Xano (nomes em português, datas em milissegundos) para os tipos do app, num único lugar.

## D4. Sessão no armazenamento seguro

O token do Xano vai para o `expo-secure-store` (Keychain ou Keystore). No navegador, usado só para testes, ele fica apenas na memória. Uma resposta 401 apaga a sessão e volta para a tela de entrar. Senha nunca é guardada.

## D5. Modo demonstração dentro do app

Um botão na tela de entrar troca a fonte de dados por uma em memória com uma cliente e ordens fictícias, com as mesmas operações da API. Serve para apresentar sem depender da internet e para testar as telas sem conta real.

## D6. Sem consultas repetidas

Como no site, os avisos e a conversa atualizam ao abrir a tela e ao puxar para baixo, sem consultar o servidor a cada poucos segundos, por causa do limite de 10 requisições a cada 20 segundos do Xano gratuito.

### D7. Assistente por regras, não por IA

O assistente responde com regras simples sobre as ordens que o app já carregou. Assim não há custo por uso, nenhuma chave de API no app nem no Xano, e nenhuma pergunta do cliente sai do aparelho. Uma IA ficaria para depois, com a chave guardada no Xano. Para falar com uma pessoa, o assistente usa a conversa da ordem, que já existe e avisa a equipe pelo sino.
