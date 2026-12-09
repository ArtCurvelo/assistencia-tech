# Spec Delta

## ADDED Requirements

### Requirement: Fotos do equipamento na ordem

A equipe SHALL poder anexar fotos à ordem de serviço, cada uma com a etapa (Entrada, Diagnóstico, Reparo ou Entrega), uma legenda opcional de até 120 caracteres e a indicação de visibilidade para o cliente. O sistema MUST aceitar somente imagens JPG, PNG ou WEBP de até 5 MB, identificadas pelo conteúdo do arquivo, e MUST limitar cada ordem a 10 fotos. Fotos MUST NOT ser anexadas a uma ordem cancelada.

#### Scenario: Foto de entrada
- **WHEN** a atendente anexa uma foto JPG com a etapa Entrada e a legenda "Tela trincada"
- **THEN** a foto aparece na galeria da ordem com a etapa, a legenda, o autor e a data

#### Scenario: Arquivo que não é imagem
- **WHEN** alguém envia um arquivo com extensão .jpg cujo conteúdo não é uma imagem
- **THEN** o envio é recusado com a mensagem para enviar uma imagem JPG, PNG ou WEBP

#### Scenario: Limite por ordem
- **WHEN** a ordem já tem 10 fotos e alguém tenta anexar outra
- **THEN** o envio é recusado com a mensagem do limite de 10 fotos

### Requirement: Quem anexa e remove fotos

O técnico MUST anexar fotos somente às ordens atribuídas a ele. Uma foto SHALL poder ser removida apenas por quem a enviou ou pelo administrador. As fotos MUST ficar em armazenamento privado, acessível só por links temporários entregues a usuários autorizados.

#### Scenario: Técnico de outra ordem
- **WHEN** um técnico tenta anexar uma foto a uma ordem de outro técnico
- **THEN** o envio é recusado por falta de permissão

#### Scenario: Remoção por outra pessoa
- **WHEN** a atendente tenta remover uma foto enviada pelo técnico
- **THEN** a remoção é recusada; o administrador consegue remover
