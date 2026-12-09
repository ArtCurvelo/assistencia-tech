# Assistência TECH — aplicativo do cliente

Aplicativo nativo (React Native com Expo e TypeScript) para o cliente acompanhar as ordens: criar conta ou entrar com a conta do portal, cadastrar aparelhos, solicitar serviço (na loja ou por motoboy), tirar dúvidas com o assistente automático, ver as ordens, aprovar ou recusar o orçamento, ver as fotos liberadas, conversar com a assistência, avaliar e ver os avisos. Mudança do OpenSpec: `add-mobile-client-app`.

Ele usa os mesmos endpoints do portal no Xano que o site usa; as regras continuam no backend.

## Abrir no celular

1. Instale o **Expo Go** no celular (Play Store ou App Store).
2. No computador, nesta pasta:

   ```powershell
   npm install
   npx expo start
   ```

3. Leia o QR code que aparece no terminal: no Android, pelo Expo Go; no iPhone, pela câmera. O computador e o celular precisam estar na mesma rede Wi-Fi (se não der, use `npx expo start --tunnel`).

Na tela de entrar, use uma **conta de cliente** do portal, toque em **Criar conta** para se cadastrar (o mesmo cadastro do site) ou em **Ver demonstração** (dados fictícios, sem internet).

## No navegador (para testes)

```powershell
npx expo start --web
```

## Verificação

```powershell
npm run typecheck
npm test
```

## Organização

| Pasta | O que tem |
|---|---|
| `App.tsx` | Navegação e sessão |
| `src/api/xano.ts` | Chamadas ao Xano e entrada só para contas de cliente |
| `src/api/mappers.ts` | Conversão das respostas do Xano para os tipos do app |
| `src/api/demo.ts` | Modo demonstração, com as mesmas regras do backend |
| `src/session.ts` | Token no armazenamento seguro do aparelho |
| `src/validation.ts` | Regras do cadastro, do aparelho e da solicitação, iguais às do site |
| `src/assistant.ts` | Assistente automático: respostas por regras com as ordens do cliente |
| `src/screens/` | Entrar, Criar conta, Minhas ordens, Ordem, Avisos, Meus aparelhos, Solicitar serviço e Assistente |
| `tests/` | Testes da conversão e do modo demonstração |
