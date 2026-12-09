# installable-app Specification

## Purpose
Define a instalação do Assistência TECH como aplicativo no celular e no computador (manifesto, ícones e service worker), sem guardar dados de ordens no aparelho.

## Requirements

### Requirement: Instalação como aplicativo

O sistema SHALL oferecer um manifesto de aplicativo com nome, cores da marca, ícones (incluindo ícone adaptável para Android e ícone para iPhone) e abertura em tela cheia, para que o navegador permita instalá-lo. Quando o navegador permitir, SHALL aparecer o botão "Instalar app"; no aplicativo já instalado, o botão MUST NOT aparecer.

#### Scenario: Instalar pelo celular
- **WHEN** o cliente abre o site no Chrome do Android e toca em "Instalar app"
- **THEN** o Assistência TECH é instalado na tela inicial e abre em tela cheia, com o ícone da marca

#### Scenario: Atalhos
- **WHEN** o usuário segura o ícone do app instalado
- **THEN** aparecem os atalhos Minhas ordens, Painel da equipe e Consultar uma ordem

### Requirement: Sem conexão e sem dados no aparelho

Sem internet, a navegação SHALL mostrar a página "Você está sem internet" com a opção de tentar de novo. O aplicativo MUST guardar no aparelho somente arquivos estáticos públicos; dados de ordens, clientes e contas MUST NOT ser armazenados em cache.

#### Scenario: Sem internet
- **WHEN** o técnico abre o app sem conexão
- **THEN** aparece a página "Você está sem internet" em vez de um erro do navegador

#### Scenario: Dados pessoais
- **WHEN** o cliente consulta uma ordem pelo app
- **THEN** os dados da ordem vêm do servidor e não ficam guardados no cache do aparelho
