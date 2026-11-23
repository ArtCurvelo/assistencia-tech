# Spec Delta

## MODIFIED Requirements

### Requirement: Cadastro de cliente com conta de acesso

O cadastro público SHALL criar um cliente e uma conta com perfil Cliente, exigindo nome, CPF, e-mail, telefone, senha e confirmação da senha, com as mesmas validações e regras de unicidade do cadastro administrativo de clientes. Após o cadastro, o sistema SHALL enviar um código de confirmação ao e-mail informado, e o cliente SHALL entrar no portal somente depois de confirmar o código.

#### Scenario: Cadastro válido
- **WHEN** um visitante preenche o cadastro com dados válidos e senhas iguais
- **THEN** o cliente e a conta são criados, um código é enviado ao e-mail e o visitante vai para a tela "Confirme seu e-mail"

#### Scenario: Confirmação diferente
- **WHEN** a confirmação da senha difere da senha
- **THEN** nenhum cliente ou conta é criado e a interface informa que as senhas não conferem

#### Scenario: E-mail já usado por uma conta
- **WHEN** o visitante usa um e-mail que já pertence a uma conta
- **THEN** o cadastro é recusado com a mensagem de que o e-mail já está cadastrado

## ADDED Requirements

### Requirement: Confirmação do e-mail por código

O código de confirmação SHALL ter 6 dígitos, valer 15 minutos e aceitar até 5 tentativas erradas. Com o código correto, a conta SHALL ser marcada como confirmada e o cliente SHALL entrar no portal. O cliente SHALL poder pedir um novo código, no máximo um por minuto. O código MUST NOT ser exibido na tela nem devolvido pela API fora do modo demonstração.

#### Scenario: Código correto
- **WHEN** o cliente digita o código recebido dentro de 15 minutos
- **THEN** a conta é confirmada e ele entra no portal

#### Scenario: Código expirado
- **WHEN** o cliente digita o código 20 minutos depois do envio
- **THEN** a confirmação é recusada com a orientação de pedir um novo código

#### Scenario: Tentativas esgotadas
- **WHEN** o cliente erra o código 5 vezes
- **THEN** a sexta tentativa é recusada mesmo com o código certo, até ele pedir um novo código

### Requirement: Login de conta não confirmada

O login de uma conta com e-mail não confirmado MUST ser recusado com a orientação de confirmar o e-mail, oferecendo o reenvio do código. Contas criadas antes desta mudança e contas da equipe SHALL ser consideradas confirmadas.

#### Scenario: Login antes de confirmar
- **WHEN** um cliente recém-cadastrado tenta entrar sem ter confirmado o e-mail
- **THEN** o login é recusado e a tela leva à confirmação do e-mail
