# Design: Aplicativo instalável

## D1. PWA em vez de app nativo

Um app nativo exigiria reescrever todas as telas em outra tecnologia e manter dois códigos. O PWA reaproveita o sistema inteiro: tudo o que o site faz já funciona no app, inclusive as fotos, as mensagens e as notificações.

## D2. Cache só do que é público e estático

O service worker guarda `offline.html`, estilo, logo, manifesto e ícones. Navegações vão sempre à rede (network-first) e caem em `offline.html` sem conexão. Respostas do backend e o WebSocket do Reflex não passam pelo cache: dados pessoais nunca ficam no aparelho, e a pessoa nunca vê uma ordem desatualizada.

## D3. Botão de instalação discreto

`pwa.js` guarda o evento `beforeinstallprompt` e só então mostra os botões marcados com `data-install-app`. No app já instalado (`display-mode: standalone`) o botão some.

## D4. Ícones gerados pelo projeto

`tools/make_app_icons.py` rasteriza as formas do `logo.svg` com numpy e grava PNG sem bibliotecas extras. O ícone "maskable" tem margem de segurança para o recorte circular do Android.
