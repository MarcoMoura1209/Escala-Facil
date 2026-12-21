
# Roadmap MVP — Pastoral

**Projeto:** Sistema de Escalas Litúrgicas para Paróquia

**Stack:** Django + HTML/CSS + HTMX + Tailwind

**Estrutura de Desenvolvimento:** Ciclo fechado por módulo (models → views → templates → HTMX)

---

## Visão Macro — Sequência de Fases

```
FASE 0  → Preparação do Ambiente
FASE 1  → Modelagem do Banco (todos os models)
FASE 2  → Autenticação (Google OAuth)
FASE 3  → Módulo Membros (ciclo fechado completo)
FASE 4  → Módulo Funções/Categorias (ciclo fechado — consolida padrão)
FASE 5  → Módulo Eventos (ciclo fechado)
FASE 6  → Módulo Indisponibilidades (formulário + persistência)
FASE 7  → Algoritmo de Escalonamento (lógica pura, isolada)
FASE 8  → Módulo Escalas (UI que consome algoritmo)
FASE 9  → Dashboard (agregação de dados)
FASE 10 → Exportações (PDF + WhatsApp)
FASE 11 → Refinamento Mobile-First & Polish Visual
FASE 12 → Landing Page + Deploy
```

**Fundamento da ordem:**

- Models primeiro → evita migrations retroativas dolorosas
- Auth logo após → todas as views subsequentes exigem `@login_required`
- Funções/Categorias antes de Eventos → Eventos depende delas
- Algoritmo isolado (Fase 7) antes da UI (Fase 8) → separar lógica de interface
- Dashboard depois dos módulos → agrega dados que já existem
- Exportações e refinamentos ao final → low-risk, high-polish tasks

---

## Visão Micro — Checklist Detalhado por Fase

### FASE 0 — Preparação do Ambiente

**Objetivo:** Ambiente local funcional com Django, PostgreSQL, Tailwind, HTMX prontos para desenvolvimento.

- [X] Criar repositório Git + `.gitignore` (template Python/Django)
- [ ] Estrutura de diretórios:
  - [ ] `docker-compose.yml` (serviços `web` e `db`)
  - [ ] `Dockerfile` (Django: Python slim, requirements.txt)
  - [X] `.env.example` (variáveis: DB, SECRET_KEY, OAuth keys)
  - [X] `manage.py` → `django-admin startproject`
- [ ] Configuração de variáveis de ambiente:
  - [X] `django-environ` instalado e configurado
  - [ ] `DATABASE_URL`, `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`
  - [ ] Credenciais Google OAuth (será usado em Fase 2)
- [ ] Testar `docker-compose up`:
  - [ ] Migrations iniciais rodando
  - [ ] Container `db` (PostgreSQL) inicializa sem erro
  - [ ] Container `web` acessa banco com sucesso
- [X] Instalar Tailwind:
  - [X] Decidir: `django-tailwind` (integrado) vs CLI standalone
  - [X] Configurar pipeline de assets (CSS gerado em `static/`)
  - [X] Testar: classe Tailwind em template base renderiza corretamente
- [ ] Instalar dependências principais:
  - [ ] `django-htmx` (middleware para detectar requisições HTMX)
  - [X] `django-allauth` (Google OAuth — será configurado em Fase 2)
  - [ ] `Pillow` (processamento de imagens, se necessário)
  - [ ] `django-crispy-forms` (opcional — facilita forms, mas não é obrigatório)
  - [ ] `weasyprint` (PDF — será usado em Fase 10)
- [X] Criar apps Django por domínio:
  - [X] `core` (configurações gerais, models transversais)
  - [X] `membros` (Membro, TipoMembro, Indisponibilidade)
  - [X] `eventos` (Evento, Funcao, categorias)
  - [X] `escalas` (Escala, EscalaItem)
- [X] Estrutura de templates:
  - [X] `templates/base.html` (herança, Tailwind carregado)
  - [X] `static/css/tailwind.css` (customizações de tokens)
  - [X] `static/js/htmx.min.js` (HTMX library)
- [X] Primeiro commit com ambiente funcional ✅

---

### FASE 1 — Modelagem do Banco

**Objetivo:** Schema completo definido e migrations criadas. Nenhum módulo de UI yet — apenas models e admin register.

#### App: membros

- [ ] **Model `Membro`**
  - [ ] Campos: `nome`, `email`, `telefone`, `tipo_membro` (FK), `ativo` (bool)
  - [ ] `__str__` retornando nome
  - [ ] Timestamps: `criado_em`, `atualizado_em`
- [ ] **Model `TipoMembro`**
  - [ ] Campos: `nome` (ex: “Acólito”, “Leitor”)
  - [ ] Relação: pode ter múltiplos `Membro`s
  - [ ] **Opcional em `Membro`:** `TipoMembro` pode ser `null=True` (grupos que escalem por headcount)
- [ ] **Model `Indisponibilidade`**
  - [ ] Campos: `membro` (FK), `data_inicio`, `data_fim`, `motivo` (texto)
  - [ ] Métodos: `is_available(data)` → bool (verifica se membro está disponível em data)

#### App: eventos

- [ ] **Model `Funcao`**
  - [ ] Campos: `nome` (ex: “Portador da Cruz”, “Leitor”), `descricao`
  - [ ] Relação `ManyToMany` com `TipoMembro` (via `ForeignKey` em `TipoMembro_Funcao`)
  - [ ] **Opcional:** `Funcao` pode ser `null=True` em relações (grupos sem funções específicas)
- [ ] **Through Model `TipoMembro_Funcao`** (se precisar de campos extras)
  - [ ] Fields: `tipo_membro` (FK), `funcao` (FK)
  - [ ] Ou usar `ManyToManyField` simples se sem campos extras
- [ ] **Model `Evento`**
  - [ ] Campos: `nome`, `data_evento`, `tipo_evento` (choices), `ativo` (bool)
  - [ ] Relação: múltiplos `Funcao`s associadas (ManyToMany)
  - [ ] **Pendência:** Definir se `Evento` armazena “quantidade de vagas por função” ou se isso é calculado dinamicamente
  - [ ] Timestamps: `criado_em`, `atualizado_em`

#### App: escalas

- [ ] **Model `Escala`**
  - [ ] Campos: `periodo` (CharField ou DateRange), `titulo`, `status` (choices: pendente/em_andamento/publicada)
  - [ ] Relação: contém múltiplos `EscalaItem`s
  - [ ] Timestamps: `criado_em`, `atualizado_em`
  - [ ] Meta: ordenação padrão por data criação descendente
- [ ] **Model `EscalaItem`**
  - [ ] Campos: `escala` (FK), `evento` (FK), `funcao` (FK, opcional), `membro` (FK, **nullable**)
  - [ ] **Crítico:** `membro = ForeignKey(Membro, null=True, blank=True)` → representa vagas não preenchidas
  - [ ] Timestamps: `criado_em`, `atualizado_em`

#### Finalizações

- [ ] Registrar todos os models no `admin.py` de cada app:

  Permite popular dados de teste facilmente

  Não é a UI final, mas ajuda a validar schema
- [ ] Criar fixtures ou script `seeds.py` com dados fake:

  5-10 membros, tipos, funções, eventos de teste

  Facilita desenvolvimento e reduz tempo de setup manual
- [ ] `python manage.py makemigrations` → gera arquivos de migração
- [ ] `python manage.py migrate` → aplica ao banco Postgres
- [ ] Validar schema no `pgAdmin` ou `dbshell`:

  - [ ] Tabelas criadas com nomes corretos
  - [ ] Chaves estrangeiras apontam correto
  - [ ] Campos nullable estão configurados (`membro` em `EscalaItem`, `TipoMembro` em `Membro`, etc.)
- [ ] **Importante:** revisar pendência identificada no design

  - [ ] Confirmar se `Evento` define quantidade de vagas por função (impacta algoritmo)
- [ ] Commit com schema completo validado ✅

---

### FASE 2 — Autenticação (Google OAuth)

**Objetivo:** Usuário (coordenador) consegue fazer login via Google, sessão persiste, views protegidas.

- [ ] Configurar Google Cloud Console:
  - [ ] Criar projeto (ex: “Pastoral”)
  - [ ] Ir para OAuth consent screen → configurar aplicativo
  - [ ] Criar credencial OAuth 2.0 (tipo: Aplicação Web)
  - [ ] URIs autorizados: `http://localhost:8000/accounts/google/login/callback/` (local) + produção depois
  - [ ] Copiar Client ID e Secret para `.env`
- [ ] Configurar Django:
  - [ ] `INSTALLED_APPS`:

    ```python
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    ```
  - [ ] `SITE_ID = 1`
  - [ ] `AUTHENTICATION_BACKENDS`:

    ```python
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
    ```
  - [ ] Variáveis `SOCIALACCOUNT_PROVIDERS` (Google config)
  - [ ] `LOGIN_REDIRECT_URL` (para onde vai após login)
  - [ ] `ACCOUNT_LOGOUT_REDIRECT_URL`
- [ ] URLs:
  - [ ] Incluir `path('accounts/', include('allauth.urls'))` no `urls.py`
- [ ] Template de login mínimo:
  - [ ] `templates/account/login.html`
  - [ ] Botão “Entrar com Google”
  - [ ] Estilizar com Tailwind
- [ ] Testar fluxo completo:
  - [ ] `localhost:8000/accounts/login/` → clica no botão Google
  - [ ] Redireciona para consent screen do Google
  - [ ] Aceita permissões
  - [ ] Volta autenticado (sessão criada)
  - [ ] Clica logout → sessão destruída
- [ ] Middleware e decorators:
  - [ ] `@login_required` em todas as views de negócio (aplicar a partir da Fase 3)
  - [ ] Middleware `LoginRequiredMiddleware` (opcional: força login em toda a app, exceto paths públicos)
- [ ] Modelo do usuário logado (Coordenador):
  - [ ] Usar model padrão `User` do Django
  - [ ] View simples de perfil: `/perfil/` → mostra nome, email, foto do Google
  - [ ] Será exibida no sidebar panel (Fase 9)
- [ ] Commit com login/logout funcional ✅

---

### FASE 3 — Módulo Membros (Ciclo Fechado Completo)

**Objetivo:** CRUD completo de Membros com interface HTMX, sem page reloads.

#### Models (já prontos de Fase 1)

- [ ] Revisar `Membro` e `TipoMembro` → nenhuma mudança esperada

#### Views Django

- [ ] **MembrosListView** (ListView)
  - [ ] GET `/membros/` → lista todos os membros ativos
  - [ ] Template exibe tabela com: nome, email, tipo, ações (editar, deletar)
  - [ ] Paginação opcional (20 por página)
- [ ] **MembrosCreateView** (CreateView)
  - [ ] GET `/membros/novo/` → renderiza modal com form (via HTMX `hx-get`)
  - [ ] POST `/membros/novo/` → salva membro, retorna parcial atualizado (lista + modal fechado)
  - [ ] Validação básica (nome obrigatório, email único)
- [ ] **MembrosUpdateView** (UpdateView)
  - [ ] GET `/membros/<id>/editar/` → renderiza modal com form preenchido
  - [ ] POST `/membros/<id>/editar/` → atualiza, retorna parcial
  - [ ] Mesma validação
- [ ] **MembrosDeleteView** (DeleteView)
  - [ ] GET `/membros/<id>/deletar/` → renderiza modal de confirmação simples
  - [ ] POST `/membros/<id>/deletar/` → deleta, retorna lista atualizada
  - [ ] Lógica: marcar como `ativo=False` (soft delete) em vez de delete físico

#### URLs

- [ ] `path('membros/', MembrosListView.as_view(), name='membros_list')`
- [ ] `path('membros/novo/', MembrosCreateView.as_view(), name='membros_create')`
- [ ] `path('membros/<int:pk>/editar/', MembrosUpdateView.as_view(), name='membros_update')`
- [ ] `path('membros/<int:pk>/deletar/', MembrosDeleteView.as_view(), name='membros_delete')`

#### Templates

- [ ] **base.html** (herança global)
  - [ ] `<html>` → `<head>` (Tailwind, HTMX)
  - [ ] Nav com links principais (Membros, Eventos, Escalas, Dashboard)
  - [ ] `{% block content %}`
  - [ ] Scripts Tailwind + HTMX ao final
- [ ] **membros/list.html**
  - [ ] Tabela com colunas: nome, email, tipo, ações
  - [ ] Botão “Novo Membro” → `hx-get="/membros/novo/"` (abre modal)
  - [ ] Modal vazio (preenchido por HTMX)
- [ ] **membros/form.html** (parcial)
  - [ ] Renderizado dentro de modal
  - [ ] Inputs: nome, email, telefone, tipo_membro (select)
  - [ ] Form tag: `hx-post="/membros/novo/"` ou `/membros/<id>/editar/`
  - [ ] Validação visual (erro inline com Tailwind)
- [ ] **membros/confirm_delete.html** (parcial)
  - [ ] Texto: “Tem certeza que deseja deletar [nome]?”
  - [ ] Botão cancelar (fecha modal), botão confirmar (POST)

#### HTMX

- [ ] **Criar/Editar:**

  ```html
  <button hx-get="/membros/novo/" hx-target="#modal" hx-swap="innerHTML">
    Novo Membro
  </button>
  ```

  - [ ] Modal div com `id="modal"` em base.html
  - [ ] Form no parcial: `hx-post="/membros/novo/" hx-target="closest .lista"`
- [ ] **Deletar:**

  - [ ] Ícone lixeira com `hx-get="/membros/<id>/deletar/"` → abre modal de confirmação
  - [ ] Botão confirmar faz `hx-delete="/membros/<id>/deletar/"`
  - [ ] Response remove `<tr id="membro-<id>">` da tabela
- [ ] Feedback visual:

  - [ ] `hx-indicator` (spinner durante requisição)
  - [ ] Toast/alert para sucesso (“Membro criado com sucesso!”)

#### Tailwind (Design System)

- [ ] Tokens aplicados (cor primária `#C2211E`, espaçamento 4px, radius 8px)
- [ ] Tabela estilizada:
  - [ ] Headers em verde secundário `#053225` (fundo escuro)
  - [ ] Linhas alternadas (background leve)
  - [ ] Ações em coluna right-aligned
- [ ] Modal:
  - [ ] Backdrop translúcido (escuro)
  - [ ] Card branca, sombra, radius 8px
  - [ ] Padding com tokens (md, lg)
- [ ] Responsivo:
  - [ ] Mobile: colunas “Nome” e “Ações” visíveis; email/tipo em dropdown ou escondidas
  - [ ] Desktop: todas as colunas

#### Testes

- [ ] Teste automatizado (pytest):
  - [ ] `test_crear_membro()`: POST com dados válidos → membro criado, status 200
  - [ ] `test_listar_membros()`: GET → lista retorna (pelo menos) membros criados
  - [ ] `test_deletar_membro()`: POST delete → membro marcado inativo, lista atualizada
- [ ] Teste manual end-to-end:
  - [ ] Criar membro → vê na lista
  - [ ] Editar → campo atualizado
  - [ ] Deletar → some da lista (sem reload)

#### Validação de Padrão

- [ ] Ciclo models → views → templates → HTMX está claro e testado
- [ ] Este é o “molde” que repetiremosnas próximas fases
- [ ] Commit com módulo Membros 100% funcional ✅

---

### FASE 4 — Módulo Funções/Categorias (Ciclo Fechado)

**Objetivo:** Repetir padrão da Fase 3 adaptado para Funções. Deve sair mais rápido (consolidação do molde).

#### Observação

Nesta fase, reutilizar ~95% do código da Fase 3 (views, templates, HTMX patterns):

- Views genéricas `CreateView`, `UpdateView`, `DeleteView`, `ListView`
- Templates: layout idêntico ao de Membros (tabela, modal, form)
- HTMX: mesmo script (`hx-get`, `hx-post`, `hx-delete`)

#### CRUD Funções

- [ ] **Views:** ListaView, CreateView, UpdateView, DeleteView para `Funcao`
  - [ ] GET/POST `/funcoes/` (lista, novo, editar, deletar)
  - [ ] Campos: nome, descrição
- [ ] **Templates:** reutilizar estrutura de membros (tabela, modal, form)
- [ ] **HTMX:** idêntico ao padrão de membros
- [ ] **Tailwind:** usar estilos já criados (tabela, modal)

#### Associação TipoMembro ↔︎ Funcao

- [ ] **View de compatibilidade:** `/funcoes/<id>/compatibilidades/` ou modal dentro da Funcao
  - [ ] Listagem de `TipoMembro`s com checkboxes (quais tipos podem fazer essa função)
  - [ ] POST → atualiza relação ManyToMany `TipoMembro_Funcao`
- [ ] **Template:**
  - [ ] Grid ou lista com checkboxes
  - [ ] Botão salvar (HTMX POST)
- [ ] **HTMX:**
  - [ ] Submissão parcial (atualizar apenas essa seção)

#### Categorias (se separadas de Funções)

- [ ] Se `Categoria` for um model independente:
  - [ ] Repetir mesmo ciclo (view, template, HTMX, Tailwind)
  - [ ] Se for simples (apenas nome, sem relações), pode ficar mínima

#### Testes

- [ ] Testes básicos de CRUD (criar, editar, listar, deletar funções)
- [ ] Teste de compatibilidade: salvar checkbox, validar relação ManyToMany

#### Validação de Padrão

- [ ] Confirmar: views genéricas são reutilizáveis
- [ ] Confirmar: templates com pequenitasjustes adaptam-se a novos models
- [ ] **Checkpoint:** Se essa fase foi fácil (lê-se: ~80% copy-paste da Fase 3), padrão consolidado ✅
- [ ] Commit com módulo Funções 100% funcional ✅

---

### FASE 5 — Módulo Eventos (Ciclo Fechado)

**Objetivo:** CRUD de Eventos com form dinâmico (detecção automática de funções — Option 3).

#### Observação

Nesta fase, `Evento` é mais complexo que `Funcao` porque:

1. Form adaptativo (exibe funções apenas se existirem para o tipo de evento)
2. Relação ManyToMany com `Funcao`

#### Models (já prontos)

- [ ] Revisar `Evento` → confirmar se armazena “vagas por função” ou deixa implícito (pendência!)
  - [ ] **Decisão:** Se `Evento` tiver campo como `vagas_por_funcao` (JSON ou modelo separado), incluir aqui
  - [ ] Se for dinâmico (calculado em tempo de escala), anotar para Fase 7

#### Views

- [ ] **EventosListView** (ListView)
  - [ ] GET `/eventos/` → lista eventos, mostra tipo, data, funções associadas
- [ ] **EventosCreateView** (CreateView)
  - [ ] GET `/eventos/novo/` → form com campo `tipo_evento` (select)
  - [ ] POST `/eventos/novo/` → validar, salvar
- [ ] **EventosUpdateView** (UpdateView)
  - [ ] GET/POST `/eventos/<id>/editar/`
- [ ] **EventosDeleteView** (DeleteView)
  - [ ] GET/POST `/eventos/<id>/deletar/`

#### Form Dinâmico (Option 3 — Detecção Automática)

- [ ] JavaScript ou HTMX listener no select `tipo_evento`:
  - [ ] Ao selecionar tipo, faz GET assíncrono: `/eventos/funcoes-por-tipo/<tipo>/`
  - [ ] View retorna JSON com lista de funções (ou parcial HTML)
  - [ ] Atualiza div com checkboxes de funções
- [ ] **Cenário A (funções existem para tipo):**
  - [ ] Exibe checkboxes com funções disponíveis
  - [ ] Usuário marca quais quer associar
- [ ] **Cenário B (nenhuma função para tipo):**
  - [ ] Exibe aviso informativo neutro: “Nenhuma função cadastrada para este tipo”
  - [ ] Link subtle “Cadastrar funções” → redireciona para `/funcoes/novo/?tipo=<tipo>`
  - [ ] Quantidade de membros (input numérico) como fallback

#### Templates

- [ ] **eventos/list.html:** tabela com eventos, mostra quantidade de funções
- [ ] **eventos/form.html:**
  - [ ] Input `tipo_evento` com listener HTMX
  - [ ] Div `#funcoes-container` (preenchida dinamicamente)
  - [ ] Form de quantidade (fallback, caso sem funções)
- [ ] **eventos/funcoes_por_tipo.html** (parcial):
  - [ ] Checklist de funções (renderizado via AJAX/HTMX)
  - [ ] Ou JSON retornado se preferir JS renderizar

#### HTMX

- [ ] Listener no select `tipo_evento`:

  ```html
  <select name="tipo_evento" hx-get="/eventos/funcoes-por-tipo/"
          hx-trigger="change" hx-target="#funcoes-container" hx-swap="innerHTML">
  ```
- [ ] Bloco HTMX no template que recarrega funções conforme tipo muda

#### Tailwind

- [ ] Reutilizar estilos de membros/funções
- [ ] Modal for form
- [ ] Checklist de funções estilizada

#### Testes

- [ ] Teste: criar evento com tipo → funções corretas aparecem
- [ ] Teste: criar evento com tipo sem funções → aviso + input de quantidade
- [ ] Teste: editar evento → funções já selecionadas aparecem pré-marcadas
- [ ] Commit com módulo Eventos + form dinâmico ✅

---

### FASE 6 — Módulo Indisponibilidades

**Objetivo:** Membros podem submeter/consultar indisponibilidades sem reload de página.

#### Models (já prontos)

- [ ] Revisar `Indisponibilidade` → `membro`, `data_inicio`, `data_fim`, `motivo`

#### Views

- [ ] **IndisponibilidadesCreateView**
  - [ ] GET `/indisponibilidades/novo/` → form com campos data_inicio, data_fim, motivo
  - [ ] POST `/indisponibilidades/novo/` → salva direto no banco (sem cache)
  - [ ] Retorna feedback visual (“Indisponibilidade registrada!”)
- [ ] **IndisponibilidadesListView**
  - [ ] GET `/indisponibilidades/` (ou `/membros/<id>/indisponibilidades/`)
  - [ ] Lista indisponibilidades do membro logado (ou do coordenador pode ver de todos)
- [ ] **IndisponibilidadesDeleteView**
  - [ ] GET/POST `/indisponibilidades/<id>/deletar/` → remove entrada

#### Templates

- [ ] **indisponibilidades/form.html:**
  - [ ] Inputs: `data_inicio` (date), `data_fim` (date), `motivo` (textarea)
  - [ ] Botão submeter (HTMX POST)
- [ ] **indisponibilidades/list.html:**
  - [ ] Tabela: data_inicio, data_fim, motivo, ações
  - [ ] Se membro logado: apenas suas indisponibilidades
  - [ ] Se coordenador: filtro por membro (dropdown)

#### HTMX

- [ ] Form submit via `hx-post`, sem reload
- [ ] Response retorna lista atualizada
- [ ] Toast de sucesso: “Indisponibilidade salva!”

#### Tailwind

- [ ] Inputs de data com estilo
- [ ] Tabela com formatação de datas

#### Persistência

- [ ] Direto em banco via model (sem Redis/cache — conforme já decidido)
- [ ] `Indisponibilidade.save()` dentro da view

#### Testes

- [ ] Teste: criar indisponibilidade → aparece na lista
- [ ] Teste: deletar indisponibilidade → some da lista
- [ ] Teste: validação de datas (fim ≥ início)
- [ ] Commit com módulo Indisponibilidades ✅

---

### FASE 7 — Algoritmo de Escalonamento (Lógica Pura)

**Objetivo:** Função/service isolado que gera `EscalaItem`s corretos, testado antes de qualquer UI HTMX.

#### Estrutura de Código

- [ ] Criar arquivo `escalas/services.py`:
  - [ ] Função principal: `gerar_escala(escala_id: int) -> List[EscalaItem]`
  - [ ] Helpers isolados para cada passo do algoritmo

#### Lógica do Algoritmo

- [ ] **Passo 1: Preparação de dados**

  ```
  evento → lista de funções necessárias
           (ou quantidade se sem funções específicas)
  ```
- [ ] **Passo 2: Filtro por disponibilidade**

  ```
  Para cada membro:
    - Chamar Indisponibilidade.is_available(evento.data)
    - Remover indisponíveis da lista
  ```
- [ ] **Passo 3: Filtro por compatibilidade**

  ```
  Para cada função necessária:
    - Filtrar TipoMembro_Funcao
    - Manter apenas membros do tipo correto
  (Se sem função específica: todos os membros válidos)
  ```
- [ ] **Passo 4: Priorização por menos escalados**

  ```
  Contar quantas vezes cada membro já está em EscalaItem
    de escalas anteriores (ou mesma escala, se regenerando)
  Ordenar crescente (menos escalado = prioritário)
  ```
- [ ] **Passo 5: Alocação com repetição**

  ```
  Para cada função necessária:
    - Percorrer lista ordenada (menos escalados primeiro)
    - Escolher primeiro membro disponível não repetido ainda
    - Se todos já foram usados: resetar contador, começar novamente
    - Se nenhum disponível: deixar vaga (EscalaItem.membro = None)
  ```
- [ ] **Passo 6: Gerar EscalaItem**

  ```
  Para cada alocação:
    - Criar EscalaItem(escala=..., evento=..., funcao=..., membro=<member or None>)
    - Salvar em batch (bulk_create para performance)
  ```

#### Casos de Teste (pytest)

- [ ] **Caso 1: Todos disponíveis, proporção 1:1 (membros vs funções)**

  ```
  3 funções, 5 membros disponíveis
  Esperado: cada membro escalado no máximo 1x (em ciclos diferentes)
  ```
- [ ] **Caso 2: Membros insuficientes**

  ```
  3 funções, 1 membro disponível
  Esperado: membro escalado 3x, sem vaga deixada (se lógica permite repetição)
  ```
- [ ] **Caso 3: Todos indisponíveis**

  ```
  3 funções, 0 membros disponíveis
  Esperado: 3 EscalaItem com membro=None (vagas vazias)
  ```
- [ ] **Caso 4: Compatibilidade reduz pool**

  ```
  Função A: tipos [Acólito]
  Função B: tipos [Acólito, Leitor]
  5 Acólitos, 3 Leitores
  Esperado: Função A só aloca Acólitos; Função B: Leitura da lista menos escalada
  ```
- [ ] **Caso 5: Regeneração (mesma Escala, diferentes tentativas)**

  ```
  Chamar gerar_escala 2x com mesma Escala
  Esperado: EscalaItems antigos deletados, novos criados (sem duplicação)
  ```

#### Execução e Validação

- [ ] Testar via Django shell:

  ```python
  from escalas.services import gerar_escala
  escala = Escala.objects.create(...)
  items = gerar_escala(escala.id)
  print(f"Gerados{len(items)} items")
  ```
- [ ] Validar output:

  - [ ] Nenhum `EscalaItem` duplicado (mesma escala, evento, funcao, membro)
  - [ ] Nenhum membro escalado antes de todos os disponíveis serem usados (exceto reset)
  - [ ] Vagas vazias têm `membro=None`

#### Documentação

- [ ] Docstring clara no código explicando lógica
- [ ] Arquivo `docs/ALGORITMO.md`:
  - [ ] Explicação passo-a-passo
  - [ ] Exemplos de entrada/saída
  - [ ] Limitações conhecidas (se houver)
- [ ] Commit com algoritmo testado e documentado ✅

---

### FASE 8 — Módulo Escalas (UI que Consome o Algoritmo)

**Objetivo:** CRUD de Escalas + UI para chamar algoritmo + edição manual de EscalaItems.

#### Models (já prontos)

- [ ] Revisar `Escala`, `EscalaItem` → nenhuma mudança esperada

#### Views

- [ ] **EscalasListView**
  - [ ] GET `/escalas/` → lista todas as escalas, mostra período, status, ações
  - [ ] Filtros opcionais: por período, por status
- [ ] **EscalasDetailView**
  - [ ] GET `/escalas/<id>/` → detalhes de uma escala
  - [ ] Renderiza tabela: evento, função, membro escalado, ações
  - [ ] Botão “Gerar Escala” (se status = pendente)
  - [ ] Botão “Editar” em cada linha de EscalaItem
- [ ] **EscalasCreateView**
  - [ ] GET/POST `/escalas/novo/` → form com período, título
  - [ ] Status inicial: `pendente`
  - [ ] Não gera items ainda (apenas container vazio)
- [ ] **GenerarEscalaView** (ação especial)
  - [ ] POST `/escalas/<id>/gerar/`
  - [ ] Chama `gerar_escala(id)` (service da Fase 7)
  - [ ] Limpa EscalaItems antigos (se reimplementar)
  - [ ] Cria novos items via algoritmo
  - [ ] Retorna resultado em modal/toast (sucesso ou erro)
- [ ] **EscalaItemEditView** (modal)
  - [ ] GET `/escala-items/<id>/editar/` → form com dropdown de membros
  - [ ] POST → atualiza `membro` (ou deixa null se deselecionar)
- [ ] **EscalaItemDeleteView** (opcional)
  - [ ] Deletar um EscalaItem individual (avançado, mas útil)
- [ ] **TransicaoStatusView**
  - [ ] POST `/escalas/<id>/publicar/` → muda status para `publicada`
  - [ ] POST `/escalas/<id>/em-andamento/` → muda para `em_andamento`
  - [ ] Validar: só pode publicar se pendente, etc.

#### Templates

- [ ] **escalas/list.html:**
  - [ ] Tabela: período, título, status (badge colorida), ações (ver, editar, deletar)
  - [ ] Botão “Nova Escala”
- [ ] **escalas/detail.html:**
  - [ ] Header: período, status (badge), título
  - [ ] Tabela: evento | função | membro | ação
  - [ ] Botão “Gerar Escala” (só se status pendente)
  - [ ] Botão “Publicar” (só se pendente)
  - [ ] Cada linha tem ícone editar (abre modal de EscalaItem)
- [ ] **escala-items/form.html** (parcial):
  - [ ] Select de membros (dropdown com todos disponíveis, ou apenas do tipo?)
  - [ ] Opção “Vaga vazia” (deixar null)
  - [ ] Botão salvar (HTMX POST)
- [ ] **escalas/generando.html** (parcial ou toast):
  - [ ] Spinner: “Gerando escala…”
  - [ ] Depois mostra resultado (sucesso ou erros)

#### HTMX

- [ ] Botão “Gerar Escala”:

  ```html
  <button hx-post="/escalas/{{ escala.id }}/gerar/"
          hx-target="#tabela-items" hx-swap="innerHTML"
          hx-indicator="#spinner">
    Gerar Escala
  </button>
  ```

  - [ ] Response retorna tabela atualizada com items gerados
- [ ] Editar EscalaItem:

  ```html
  <a hx-get="/escala-items/{{ item.id }}/editar/"
     hx-target="#modal" hx-swap="innerHTML">
    ✏️
  </a>
  ```

  - [ ] Modal abre, user seleciona membro, faz `hx-post`
  - [ ] Tabela atualiza (linha específica ou toda)
- [ ] Transição de status:

  ```html
  <button hx-post="/escalas/{{ escala.id }}/publicar/"
          hx-swap="outerHTML">
    Publicar
  </button>
  ```

#### Tailwind

- [ ] Tabela grande (evento, função, membro, ações)
  - [ ] Coluna “status” usa badges (`bg-yellow-100 text-yellow-800` para pendente, etc.)
  - [ ] Botões de ação alinhados à direita
- [ ] Modal de edição (reutilizar estilo de Membros/Eventos)
- [ ] Responsivo: tabela scrollável em mobile, ou collapse de colunas

#### Lógica de Negócio

- [ ] **Bloqueio:** Escala com status `publicada` não pode ser editada (desabilitar botões, retornar erro se tentar)
- [ ] **Reset:** Chamar `gerar_escala` novamente limpa items antigos (ou avisar que vai sobrescrever?)
- [ ] **Validação:** Só pode gerar se houver eventos associados (conforme model define)

#### Testes

- [ ] Teste: criar escala, gerar items → conta de items correto
- [ ] Teste: editar item (trocar membro) → atualiza
- [ ] Teste: publicar escala → status muda, bloqueio ativado
- [ ] Teste: gerar 2x → items antigos removidos, novos criados
- [ ] Commit com módulo Escalas + algoritmo integrado ✅

---

### FASE 9 — Dashboard

**Objetivo:** View agregada que centraliza informações principais; sidebar com perfil e nav.

#### Views

- [ ] **DashboardView**
  - [ ] GET `/dashboard/` ou `/` (página inicial pós-login)
  - [ ] Queries:
    - [ ] Próximos 5 eventos (ordenados por data)
    - [ ] Escalas pendentes (status = pendente)
    - [ ] Indisponibilidades recentes (últimos 7 dias)
    - [ ] Contador: total de membros, eventos, escalas
  - [ ] Usar `select_related` e `prefetch_related` para evitar N+1

#### Templates

- [ ] **base.html** (revisado com sidebar):
  - [ ] Sidebar lateral (sempre visível em desktop, colapsável em mobile):
    - [ ] Foto de perfil (clicável → abre panel)
    - [ ] Nome do coordenador logado
    - [ ] Menu principal: Dashboard, Membros, Eventos, Funções, Escalas
    - [ ] Botão logout
  - [ ] Painel lateral (profile panel):
    - [ ] Foto, nome, email do usuário
    - [ ] Link “Editar perfil” (opcional, pode não incluir no MVP)
    - [ ] Botão logout
    - [ ] 1 ação rápida (ex: “Nova Escala”)
  - [ ] Main content area com `{% block content %}`
- [ ] **dashboard/dashboard.html:**
  - [ ] Grid com cards:
    - [ ] “Próximos Eventos” (card com lista)
    - [ ] “Escalas Pendentes” (card com lista)
    - [ ] “Indisponibilidades Recentes” (card com lista)
    - [ ] “Estatísticas” (números: total membros, eventos, escalas)
  - [ ] Links em cada card direcionam para módulo completo

#### HTMX

- [ ] Painel de perfil pode ser carregado via `hx-get` (opcional, para polish posterior)
- [ ] Aqui é mais estático; pouca interação HTMX necessária

#### Tailwind

- [ ] Layout sidebar + main:

  ```css
  display: grid;
  grid-template-columns: 250px 1fr; /* sidebar + content */
  @media (max-width: 768px) {
    grid-template-columns: 1fr; /* stack em mobile */
  }
  ```
- [ ] Cards com sombra, radius, padding (tokens)
- [ ] Sidebar: background secundário `#053225`, texto branco
- [ ] Texto do body `#252222`

#### Otimizações

- [ ] Queries no dashboard:

  ```python
  proximos_eventos = Evento.objects.filter(
      data_evento__gte=today
  ).order_by('data_evento')[:5]
  escalas_pendentes = Escala.objects.filter(
      status='pendente'
  ).select_related('...').prefetch_related('...')
  ```

#### Responsividade

- [ ] Desktop: sidebar fixa à esquerda, cards em grid 2-3 colunas
- [ ] Tablet: sidebar colapsável, cards em grid 2 colunas
- [ ] Mobile: sidebar horizontal (dropdown com hambúrguer), cards empilhados (1 coluna)

#### Testes

- [ ] Teste: dashboard carrega sem erros
- [ ] Teste: queries não disparam N+1 (validar com `assertNumQueries`)
- [ ] Commit com dashboard funcional ✅

---

### FASE 10 — Exportações (PDF + WhatsApp)

**Objetivo:** Gerar PDF e texto WhatsApp-ready a partir de uma Escala.

#### PDF

- [ ] Instalação de dependência:

  - [ ] `weasyprint` (já instalado em FASE 0)
  - [ ] Validar compatibilidade no container Docker
- [ ] View de geração:

  ```python
  def escala_pdf(request, escala_id):
      escala = get_object_or_404(Escala, id=escala_id)
      html_string = render_to_string('escalas/pdf_template.html', {'escala': escala})
      html = HTML(string=html_string)
      result = html.write_pdf()
      return HttpResponse(result, content_type='application/pdf')
  ```
- [ ] Template PDF (`escalas/pdf_template.html`):

  - [ ] Tabela simples: evento, função, membro
  - [ ] Header: título, período, data de geração
  - [ ] Footer: dados da paróquia (se aplicável)
  - [ ] CSS simples (sem Tailwind; WeasyPrint tem suporte CSS limitado)
- [ ] URL:

  - [ ] `path('escalas/<int:pk>/pdf/', escala_pdf, name='escala_pdf')`
- [ ] Botão em template:

  ```html
  <a href="{% url 'escala_pdf' escala.id %}" class="...">
    📄 Baixar PDF
  </a>
  ```

#### WhatsApp Text

- [ ] View simples que retorna plain text:

  ```python
  def escala_whatsapp(request, escala_id):
      escala = get_object_or_404(Escala, id=escala_id)
      text = gerar_texto_whatsapp(escala)
      return HttpResponse(text, content_type='text/plain; charset=utf-8')
  ```
- [ ] Function `gerar_texto_whatsapp(escala)` em `services.py`:

  ```
  Escala: {período}

  📅 {data}

  {evento} - {função}: {membro}
  {evento} - {função}: {membro}
  ...

  Gerado em: {data_agora}
  ```
- [ ] Usuário copia texto → cola no WhatsApp
- [ ] URL:

  - [ ] `path('escalas/<int:pk>/whatsapp/', escala_whatsapp, name='escala_whatsapp')`
- [ ] Botão em template:

  ```html
  <button hx-get="{% url 'escala_whatsapp' escala.id %}"
          hx-target="body" onclick="copyToClipboard(this)">
    💬 Copiar para WhatsApp
  </button>
  ```
- [ ] JavaScript simples para copiar clipboard:

  ```jsx
  function copyToClipboard(element) {
      // Fetch texto via HTMX, copia clipboard
  }
  ```

#### Testes

- [ ] Teste: PDF gerado contém dados da escala
- [ ] Teste: WhatsApp text contém formato correto
- [ ] Commit com exportações funcional ✅

---

### FASE 11 — Refinamento Mobile-First & Polish Visual

**Objetivo:** Revisar todos os módulos em diferentes breakpoints, corrigir spacing, refinar detalhes.

#### Revisão de Breakpoints

- [ ] Testar em viewport:
  - [ ] 375px (iPhone SE)
  - [ ] 768px (iPad)
  - [ ] 1024px (Desktop)
  - [ ] 1440px (Desktop grande)
- [ ] Pontos a validar:
  - [ ] Textos legíveis (tamanho de fonte não é responsivo demais)
  - [ ] Tabelas legíveis (scroll em mobile, sem truncar)
  - [ ] Modais centralizadas, com altura mínima
  - [ ] Botões com tamanho de toque adequado (mínimo 44px em mobile)
  - [ ] Sidebar colapsada em mobile

#### Correção de Spacing

- [ ] Identificar inconsistências reportadas no design:
  - [ ] Componentes reutilizáveis (“Reutilizaveis” frame no Figma)
  - [ ] Dashboard (prioridade alta)
  - [ ] Modais (padding/margin)
  - [ ] Inputs e labels
- [ ] Ajustar com tokens (xs/sm/md/lg/xl):
  - [ ] Cards: padding consistente
  - [ ] Entre elementos (gaps em flexbox)
  - [ ] Margens de topo/base em seções

#### Refinamentos Visuais

- [ ] Modal:
  - [ ] Revisar cor de fundo (mudança de vermelho → branco/surface, se aprovada coordenadora)
  - [ ] Sombra consistente
  - [ ] Border radius, padding
- [ ] Cores semânticas:
  - [ ] Textos do corpo: `#252222`
  - [ ] Links inline: `#C2211E` (vermelho)
  - [ ] Não aplicar vermelho em headings/large text (conforme design system)
- [ ] Estados interativos:
  - [ ] Hover em botões (opacidade, sombra)
  - [ ] Focus em inputs (outline ou underline sutil)
  - [ ] Disabled (cinzento, opacidade)

#### Acessibilidade Básica

- [ ] Contraste:
  - [ ] Texto on backgrounds (validar com ferramentas ou visualmente)
  - [ ] Mínimo WCAG AA (4.5:1 para texto pequeno)
- [ ] Tamanhos de toque:
  - [ ] Botões, checkboxes, inputs: mínimo 44×44px em mobile
- [ ] Labels e alt text:
  - [ ] Inputs têm `<label>` associado (`for` + `id`)
  - [ ] Ícones têm `aria-label` se não houver texto

#### Testes Manuais

- [ ] Testar em navegadores reais (Chrome, Firefox, Safari em mobile/desktop)
- [ ] Testar em device real (celular, tablet)
- [ ] Commit com refinamentos e polish ✅

---

### FASE 12 — Landing Page + Deploy

**Objetivo:** Página de boas-vindas pública, ambiente de produção funcional.

#### Landing Page

- [ ] Página estática pública (`/`):

  - [ ] Hero section (título, descrição breve, CTA “Entrar”)
  - [ ] Seção de features (3-4 pontos sobre o sistema)
  - [ ] Seção de como funciona (resumo do workflow)
  - [ ] CTA no final (“Comece agora”)
  - [ ] Footer com info de contato (já existe, conforme Figma)
- [ ] Template `home/landing.html`:

  - [ ] Tailwind, design system (cores, tipografia, spacing)
  - [ ] Responsivo (mobile-first)
  - [ ] Acesso público (sem `@login_required`)
- [ ] View simples:

  ```python
  class LandingView(TemplateView):
      template_name = 'home/landing.html'
  ```
- [ ] URL:

  - [ ] `path('', LandingView.as_view(), name='landing')`
  - [ ] Redirecionar `/dashboard/` se já logado (ou mostrar conteúdo diferente)

#### Footer

- [ ] Reutilizar footer do Figma (se já desenhado)
- [ ] Incluir em `base.html` (após `{% block content %}`)
- [ ] Links: Privacy (se houver), Contato, Créditos

#### Deploy

- [ ] Configurar produção:
  - [ ] `DEBUG = False`
  - [ ] `ALLOWED_HOSTS = ['seu-dominio.com']`
  - [ ] `SECRET_KEY` gerada aleatória, em `.env`
  - [ ] `SECURE_SSL_REDIRECT = True` (se HTTPS)
  - [ ] `SESSION_COOKIE_SECURE = True`
- [ ] Preparar `docker-compose.prod.yml`:
  - [ ] Serviço `web` com gunicorn (em vez de `runserver`)
  - [ ] Serviço `db` com volumes para persistência
  - [ ] Nginx reverse proxy (opcional, mas recomendado)
- [ ] Escolher hospedagem:
  - [ ] VPS (DigitalOcean, Linode, etc.)
  - [ ] PaaS (Railway, Render, Heroku)
  - [ ] Validar custo e suporte PostgreSQL
- [ ] Setup inicial:
  - [ ] Clonar repo no servidor
  - [ ] Build Docker image
  - [ ] Rodar migrações no banco de produção
  - [ ] Seed com dados iniciais (se necessário)
  - [ ] Testar login (Google OAuth com domínio real)
- [ ] Backup e monitoramento:
  - [ ] Configurar backup automático do PostgreSQL (diário ou semanal)
  - [ ] Validar logs e alertas (opcional para MVP)

#### Testes em Produção

- [ ] Smoke test:
  - [ ] Landing page carrega
  - [ ] Login com Google funciona
  - [ ] Dashboard acessível após login
  - [ ] CRUD de um módulo funciona (ex: criar membro)
  - [ ] Exportação de PDF
- [ ] Performance:
  - [ ] Página não carrega em >3s
  - [ ] Queries não disparam N+1 (validar em ferramentas de debug)

#### Documentação

- [ ] README com instruções:
  - [ ] Setup local (docker-compose up)
  - [ ] Variáveis de ambiente
  - [ ] Rodando testes
  - [ ] Deploy
- [ ] Commit com landing page + deploy ✅

---

## Sumário Executivo

| Fase | Foco               | Duração Est. | Risco          | Saída                                  |
| ---- | ------------------ | -------------- | -------------- | --------------------------------------- |
| 0    | Ambiente           | 1-2 dias       | Baixo          | Docker funcional, Tailwind+HTMX prontos |
| 1    | Models             | 2-3 dias       | Médio         | Schema PostgreSQL validado              |
| 2    | OAuth              | 1-2 dias       | Médio         | Login/logout funcionando                |
| 3    | Membros            | 3-5 dias       | Médio         | CRUD completo, padrão estabelecido     |
| 4    | Funções          | 2-3 dias       | Baixo          | Padrão consolidado                     |
| 5    | Eventos            | 2-3 dias       | Médio         | Form dinâmico testado                  |
| 6    | Indisponibilidades | 2 dias         | Baixo          | Persistência funcionando               |
| 7    | Algoritmo          | 3-4 dias       | **Alto** | Testes validados, sem UI                |
| 8    | Escalas            | 3-4 dias       | Médio         | UI + algoritmo integrados               |
| 9    | Dashboard          | 2-3 dias       | Baixo          | Agregação e sidebar funcionando       |
| 10   | Exportações      | 2 dias         | Baixo          | PDF e WhatsApp gerando                  |
| 11   | Polish             | 2-3 dias       | Baixo          | Refinamentos visuais concluídos        |
| 12   | Deploy             | 2-3 dias       | Médio         | Sistema em produção                   |

**Total estimado: 28-45 dias** (variável conforme experiência com Django e complexidade dos ajustes)

---
