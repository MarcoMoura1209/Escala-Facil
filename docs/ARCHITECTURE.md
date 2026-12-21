# Escala Fácil --- Arquitetura do Projeto

> **Objetivo deste documento:** explicar como o projeto está organizado,
> qual é a responsabilidade de cada app, onde cada regra de negócio deve
> ficar e quais decisões ainda precisam ser tomadas.
>
> Este documento serve como ponto de retomada para o próprio
> desenvolvedor e como material de integração para novos colaboradores.

**Status:** arquitetura inicial do MVP\
**Stack prevista:** Django, PostgreSQL, HTML, Tailwind CSS e HTMX\
**Última revisão:** dezembro de 2026

------------------------------------------------------------------------

## 1. Visão geral

O Escala Fácil é um sistema web para auxiliar a organização das escalas
litúrgicas de uma paróquia.

O sistema deve permitir que a coordenação:

-   cadastre e gerencie os membros;
-   defina os tipos de membros e as funções que eles podem desempenhar;
-   cadastre celebrações e suas necessidades;
-   registre períodos de indisponibilidade;
-   gere escalas automaticamente, considerando disponibilidade,
    compatibilidade e equilíbrio;
-   revise e edite as escalas manualmente;
-   publique ou compartilhe as escalas, inclusive por PDF e texto para
    WhatsApp.

A ideia central da arquitetura é separar o sistema por **domínios de
negócio**. Cada app Django deve cuidar de uma área de responsabilidade
coerente, e não necessariamente de apenas um model ou de uma tela.

## 2. Estrutura de apps

Estrutura proposta para o MVP:

``` text
project/
├── accounts/
├── members/
├── liturgy/
├── schedules/
├── dashboard/
├── core/
│
├── config/
├── templates/
├── static/
├── manage.py
└── ...
```

  -----------------------------------------------------------------------
  App                                 Responsabilidade
  ----------------------------------- -----------------------------------
  `accounts`                          Autenticação, usuário e acesso ao
                                      sistema

  `members`                           Pessoas que podem ser escaladas,
                                      seus tipos e disponibilidades

  `liturgy`                           Celebrações, funções litúrgicas e
                                      requisitos de cada celebração

  `schedules`                         Criação, geração, revisão e
                                      publicação das escalas

  `dashboard`                         Visão resumida e agregada das
                                      informações

  `core`                              Recursos técnicos realmente
                                      compartilhados entre apps
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 3. Responsabilidade de cada app

### 3.1 `accounts` --- Usuários e autenticação

**Pergunta que este app responde:** quem está acessando e administrando
o sistema?

Responsabilidades:

-   autenticação e logout;
-   integração com Google OAuth, se mantida;
-   gerenciamento da sessão;
-   dados e perfil do usuário que administra o sistema;
-   regras de acesso relacionadas à conta.

Modelos:

-   `CustomUser` --- modelo de usuário personalizado do projeto.

O app `accounts` representa os usuários do sistema. Eles não são
necessariamente membros da equipe litúrgica. Um coordenador pode
administrar escalas sem ser cadastrado como membro escalável.

**Não colocar aqui:** `Membro`, `TipoMembro` ou `Indisponibilidade`.

### 3.2 `members` --- Pessoas e disponibilidade

**Pergunta que este app responde:** quem pode participar das celebrações
e quando essa pessoa está disponível?

Responsabilidades:

-   cadastro, edição, consulta e desativação de membros;
-   gerenciamento dos tipos de membro;
-   registro de indisponibilidades;
-   consulta da disponibilidade de um membro em determinada data.

Modelos principais:

-   `Membro`
    -   nome;
    -   e-mail;
    -   telefone;
    -   tipo de membro;
    -   situação ativa/inativa;
    -   timestamps.
-   `TipoMembro`
    -   nome, por exemplo: Acólito, Leitor ou Salmista.
-   `Indisponibilidade`
    -   membro;
    -   data inicial;
    -   data final;
    -   motivo;
    -   método ou regra para verificar disponibilidade em uma data.

**Não colocar aqui:** eventos, funções litúrgicas ou escalas.

**Observação sobre compatibilidade:** o tipo de membro informa quais
funções uma pessoa pode exercer. A relação de compatibilidade será
mantida pelo domínio `liturgy`, pois ela é definida em função das
funções litúrgicas. O app `liturgy` poderá referenciar `TipoMembro` por
uma chave estrangeira.

### 3.3 `liturgy` --- Celebrações e organização litúrgica

**Pergunta que este app responde:** quais celebrações serão realizadas e
quais funções e quantidades são necessárias em cada uma?

Responsabilidades:

-   cadastro e gerenciamento de eventos/celebrações;
-   cadastro e gerenciamento das funções litúrgicas;
-   definição das funções que podem ser associadas aos tipos de membro;
-   definição das necessidades de cada evento, incluindo quantidade de
    vagas por função.

Modelos principais propostos:

-   `Evento`
    -   nome;
    -   data e horário;
    -   tipo de celebração;
    -   situação ativa/inativa;
    -   demais informações próprias da celebração.
-   `Funcao`
    -   nome;
    -   descrição.
-   `TipoMembroFuncao` (ou relação ManyToMany com `through`)
    -   relaciona `TipoMembro` de `members` a `Funcao` de `liturgy`;
    -   representa a compatibilidade entre tipo de membro e função.
-   `EventoFuncao`
    -   relaciona `Evento` a `Funcao`;
    -   armazena a quantidade de vagas daquela função naquele evento.

Exemplo de requisitos de uma celebração:

  Evento             Função           Quantidade
  ------------------ -------------- ------------
  Missa de domingo   Leitor                    2
  Missa de domingo   Salmista                  1
  Missa de domingo   Comentarista              1

A entidade `EventoFuncao` é uma proposta importante de modelagem: em vez
de uma relação ManyToMany simples entre evento e função, uma entidade
intermediária permite guardar atributos da relação, como a quantidade de
vagas.

**Categorias:** só criar um model `Categoria` se houver uma necessidade
real e regras ou dados próprios. Se for apenas uma classificação simples
do evento, avaliar se um campo de escolhas resolve.

**Não colocar aqui:** membros, indisponibilidades, escalas ou o
algoritmo que distribui as pessoas.

### 3.4 `schedules` --- Escalas e distribuição de pessoas

**Pergunta que este app responde:** quem ocupará cada vaga de cada
celebração?

Responsabilidades:

-   criar e consultar escalas por período;
-   incluir os eventos que farão parte da escala;
-   gerar uma distribuição automática;
-   permitir revisão e edição manual;
-   indicar vagas não preenchidas;
-   controlar o estado da escala, como pendente, em revisão ou
    publicada;
-   preparar representações da escala para PDF e WhatsApp.

Modelos principais:

-   `Escala`
    -   título;
    -   período;
    -   status;
    -   timestamps.
-   `EscalaItem`
    -   escala;
    -   evento;
    -   função;
    -   membro (pode ser nulo para representar vaga não preenchida);
    -   timestamps.

O app `schedules` consulta informações de `members` e `liturgy`, mas é
dono das regras de distribuição e dos registros de escala.

#### Organização interna sugerida

``` text
schedules/
├── models.py
├── views.py
├── forms.py
├── urls.py
├── services/
│   ├── generator.py
│   ├── candidates.py
│   ├── balancing.py
│   └── exports/
│       ├── pdf.py
│       └── whatsapp.py
├── templates/
│   └── schedules/
└── tests/
```

Responsabilidade dos serviços:

-   `generator.py`: coordena o processo de geração da escala.
-   `candidates.py`: encontra membros elegíveis para cada vaga,
    considerando disponibilidade e compatibilidade.
-   `balancing.py`: aplica os critérios de distribuição equilibrada,
    como priorizar quem foi menos escalado.
-   `exports/pdf.py`: prepara a saída em PDF.
-   `exports/whatsapp.py`: prepara o texto formatado para
    compartilhamento.

O algoritmo deve ser independente das views e dos templates. Assim, pode
ser testado sem depender da interface.

### 3.5 `dashboard` --- Painel inicial

**Pergunta que este app responde:** o que o coordenador precisa saber ao
entrar no sistema?

Responsabilidades:

-   mostrar próximos eventos;
-   mostrar escalas pendentes ou incompletas;
-   mostrar indisponibilidades recentes;
-   apresentar contadores e indicadores;
-   oferecer atalhos para ações frequentes.

No início, não precisa ter models próprios. Ele agrega informações de
`members`, `liturgy` e `schedules`.

O dashboard não deve se tornar o lugar onde ficam as regras de cadastro
ou geração. Ele apresenta informações e direciona o usuário aos apps
responsáveis.

### 3.6 `core` --- Recursos compartilhados

**Pergunta que este app responde:** existe algum recurso técnico
genérico que vários apps precisam reutilizar?

Possíveis conteúdos:

-   model abstrato de timestamps;
-   mixins genéricos;
-   validadores reutilizáveis;
-   utilitários sem dono de domínio específico;
-   constantes realmente globais.

Exemplo: um `TimeStampedModel` abstrato com `criado_em` e
`atualizado_em`, caso vários models precisem desses campos.

**Regra:** não usar `core` como uma pasta genérica para coisas que ainda
não têm lugar. Se uma funcionalidade pertence claramente a membros,
liturgia ou escalas, ela deve ficar naquele app.

Também é aceitável começar com um `core` praticamente vazio. Não é
necessário criar abstrações antes de existir repetição ou necessidade
concreta.

------------------------------------------------------------------------

## 4. Como os apps se relacionam

Fluxo conceitual da geração de uma escala:

``` text
                  accounts
              identifica o usuário
                      |
                      v
                  dashboard
              apresenta informações
                      |
                      v
                  schedules
              solicita a geração
                 /        \
                v          v
             members     liturgy
          pessoas e      eventos,
        disponibilidade funções e vagas
                \          /
                 v        v
                  schedules
             aplica as regras
             e salva a escala
                      |
                      v
             PDF / texto WhatsApp
```

Em termos de responsabilidade:

1.  `accounts` identifica quem está usando o sistema.
2.  `members` informa quais pessoas existem e quando estão disponíveis.
3.  `liturgy` informa quais celebrações existem e quais funções/vagas
    são necessárias.
4.  `schedules` combina essas informações, distribui as pessoas e salva
    o resultado.
5.  `dashboard` apresenta um resumo do estado do sistema.

------------------------------------------------------------------------

## 5. Regras e princípios de arquitetura

1.  **Organizar por domínio, não por operação.** Não criar apps
    separados para cadastrar, editar ou excluir uma entidade.
2.  **Um app pode ter vários models.** O critério é a coesão da
    responsabilidade, não a quantidade de tabelas.
3.  **Evitar apps minúsculos sem autonomia.** Um novo app só deve surgir
    quando existir um domínio ou conjunto de regras suficientemente
    independente.
4.  **Manter o algoritmo em `schedules`.** A geração de escalas é
    responsabilidade desse domínio.
5.  **Separar regra de negócio de interface.** Views recebem requisições
    e coordenam o fluxo; serviços implementam operações de negócio mais
    complexas.
6.  **Evitar dependências circulares.** `members` não deve precisar
    importar serviços de `schedules`, por exemplo.
7.  **Não transformar `core` em depósito.** Código específico deve
    permanecer no app dono daquela responsabilidade.
8.  **Não antecipar abstrações sem necessidade.** Começar simples e
    refatorar quando houver uma razão concreta.
9.  **Testar regras importantes.** Especialmente compatibilidade,
    disponibilidade, vagas não preenchidas e equilíbrio da distribuição.

------------------------------------------------------------------------

## 6. Decisões pendentes e pontos para confirmar

Este documento registra a arquitetura proposta, mas algumas decisões de
modelagem ainda precisam ser confirmadas no código e nos requisitos.

-   [ ] Confirmar os campos definitivos de `CustomUser` e a configuração
    de autenticação.
-   [ ] Definir os campos definitivos de `Evento`, incluindo data,
    horário e tipo de celebração.
-   [ ] Confirmar `EventoFuncao` como model intermediário para armazenar
    a quantidade de vagas por função.
-   [ ] Definir se `TipoMembroFuncao` será um model explícito
    (`through`) ou uma relação ManyToMany simples.
-   [ ] Definir se `Categoria` será um model próprio ou apenas uma
    classificação por choices.
-   [ ] Definir como uma `Escala` seleciona os eventos de um período.
-   [ ] Confirmar os estados possíveis de uma escala e as transições
    permitidas.
-   [ ] Definir os critérios exatos de equilíbrio do algoritmo e como
    contar escalas anteriores.
-   [ ] Definir se o sistema atenderá uma única paróquia ou várias. Se
    houver suporte a várias paróquias, avaliar um domínio próprio para
    organizações/paróquias e isolamento de dados.

Não trate uma decisão pendente como se já estivesse implementada.
Atualize esta seção quando uma decisão for tomada.

------------------------------------------------------------------------

## 7. Como retomar o projeto depois de uma pausa

Ao voltar a trabalhar no projeto:

1.  Leia este `ARCHITECTURE.md` para recuperar a visão geral.
2.  Leia o `README.md` para lembrar como configurar e executar o
    projeto.
3.  Consulte o roadmap para descobrir a fase atual e a próxima tarefa.
4.  Confira o Git (`git status`, últimos commits e branch atual) para
    identificar o estado real do código.
5.  Compare o código existente com as responsabilidades descritas aqui.
6.  Atualize este documento se alguma decisão de arquitetura tiver
    mudado.

**Importante:** este documento explica a arquitetura pretendida. O
código e as migrations mostram o que está efetivamente implementado. Se
houver divergência, registre-a e decida se o código ou a documentação
precisa ser atualizado.

------------------------------------------------------------------------

## 8. Como manter esta documentação útil

Atualize este arquivo sempre que:

-   criar, remover ou renomear um app;
-   mover um model de um app para outro;
-   alterar relações importantes entre models;
-   mudar a responsabilidade de um serviço;
-   tomar uma decisão arquitetural que afete outros módulos.

Para decisões relevantes, registre também um pequeno documento em
`docs/decisions/`, por exemplo:

``` text
docs/
├── ARCHITECTURE.md
└── decisions/
    ├── 0001-organizacao-dos-apps.md
    ├── 0002-requisitos-de-funcoes-por-evento.md
    └── 0003-criterios-do-algoritmo-de-escalas.md
```

Cada registro de decisão pode conter:

-   **Contexto:** qual problema surgiu?
-   **Decisão:** o que foi escolhido?
-   **Alternativas:** o que foi considerado?
-   **Consequências:** o que fica mais fácil ou mais difícil?

A documentação deve ser curta o suficiente para continuar sendo
atualizada e clara o suficiente para alguém entender o projeto sem
depender da memória de quem o iniciou.
