# Biblioteca / Empréstimos — Desafio Individual N3

**Estudante:** Wagner Costa Guedes
**Curso:** Técnico em Desenvolvimento de Sistemas — SENAI Aparecida de Goiânia
**Unidade curricular:** Programação de Aplicativos — Avaliação Somativa N3
**Tema escolhido:** Biblioteca / Empréstimos
**Repositório GitHub:** https://github.com/Wagner-debug/atvFinal

Sistema web completo em Python, Django e Django Templates
(HTML5, CSS3 e Bootstrap 5) para controlar o acervo de uma
biblioteca, os leitores cadastrados e os empréstimos feitos.

## O que o sistema faz

- **Livros:** cadastrar, listar (com busca), ver detalhe,
  editar e excluir.
- **Leitores:** cadastrar, listar (com busca), ver detalhe,
  editar e excluir.
- **Empréstimos:** cadastrar ligando um livro a um leitor,
  listar (com busca e filtro por status), ver detalhe,
  editar (por exemplo, registrar a devolução) e excluir.
- Página inicial com os totais de livros, leitores,
  empréstimos e empréstimos em aberto.
- Mensagens de sucesso/erro após cada operação
  (`django.contrib.messages`).

## Models e relacionamentos

Arquivo: `biblioteca/models.py`

| Model | Campos principais | Relacionamento |
|---|---|---|
| `Livro` | título, autor, ISBN (único, opcional), ano de publicação, quantidade total, ativo | — |
| `Leitor` | nome, e-mail (único), telefone, matrícula (única), data de cadastro | — |
| `Emprestimo` | data do empréstimo, devolução prevista, devolução real, status (`choices`: Emprestado, Devolvido, Atrasado), observações | `livro = ForeignKey(Livro, on_delete=PROTECT)` e `leitor = ForeignKey(Leitor, on_delete=PROTECT)` |

Decisões importantes para a defesa:

- **`on_delete=PROTECT`:** apagar um livro ou leitor que já
  tem empréstimo é bloqueado, para o histórico de
  empréstimos não ser apagado junto. Com `CASCADE`, o
  histórico sumiria.
- **`choices` no status:** evita erro de digitação, porque
  o status só pode ser um dos valores definidos.
- **`__str__` nos três models:** deixa os registros legíveis
  no Admin, nos formulários e nas telas.
- **Validação no `clean()` dos models:** a devolução
  prevista/real não pode ser antes do empréstimo, marcar
  como "Devolvido" exige a data de devolução real, livro
  inativo ou sem exemplar disponível não pode ser
  emprestado, e o ano de publicação não pode ser futuro.

## Estrutura do projeto (MVT)

```text
biblioteca-emprestimos-n3/
├── manage.py
├── requirements.txt
├── README.md
├── DIARIO_IA.md
├── .gitignore
├── config/                  # configurações do projeto Django
│   ├── settings.py
│   └── urls.py
└── biblioteca/              # app principal
    ├── models.py            # Livro, Leitor, Emprestimo
    ├── forms.py             # ModelForms com Bootstrap
    ├── views.py             # CRUD + home
    ├── urls.py              # rotas nomeadas do app
    ├── admin.py
    ├── management/commands/ # popular_biblioteca (dados de exemplo)
    ├── tests.py             # testes com django.test.TestCase
    ├── migrations/
    └── templates/biblioteca/
        ├── base.html        # layout com {% extends %}/{% block %}
        ├── home.html
        ├── livro_list.html / livro_detail.html
        ├── leitor_list.html / leitor_detail.html
        ├── emprestimo_list.html / emprestimo_detail.html
        ├── form.html        # formulário com {% csrf_token %}
        └── confirm_delete.html
```

Segurança e qualidade:

- `{% csrf_token %}` em todos os formulários POST.
- `get_object_or_404` nas views de detalhe, edição e
  exclusão (registro inexistente responde 404, não 500).
- Validação de entradas pelos `ModelForm`s: formulário
  inválido volta para a tela com os erros, sem erro 500.
- Excluir registro protegido por `PROTECT` mostra aviso e
  mantém o registro, também sem erro 500.
- Código em PEP 8 (4 espaços, `snake_case`,
  `PascalCase` nas classes) e docstrings nas classes e
  funções principais.

## Como rodar localmente

Pré-requisito: Python 3.10 ou mais novo.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows (PowerShell)
venv\Scripts\Activate.ps1

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Criar as tabelas no banco SQLite local
python manage.py migrate

# 4. Popular com dados de exemplo para demonstração
#    (livros disponíveis, em uso, atrasado, devolvidos
#    e um livro inativo/bloqueado; pode rodar de novo
#    sem duplicar)
python manage.py popular_biblioteca

# 5. (Opcional) Criar um usuário para o Django Admin
python manage.py createsuperuser

# 6. Subir o servidor de desenvolvimento
python manage.py runserver
```

Depois, abra http://127.0.0.1:8000/ no navegador.
O Admin fica em http://127.0.0.1:8000/admin/.

## Como rodar os testes

```bash
python manage.py test
```

A suíte (`biblioteca/tests.py`, com `django.test.TestCase`)
valida os models, o relacionamento entre eles, o
`on_delete=PROTECT`, a validação de datas e as principais
views (listagem, busca, cadastro, edição, exclusão, 404 e
formulário inválido sem erro 500).

## Checklist de conformidade (N3)

- [x] Separação clara entre `models.py`, `views.py`,
      `urls.py` do app e pasta `templates/`
- [x] Mínimo de 2 models relacionados (são 3) e `__str__`
- [x] Herança com `base.html` (`{% extends %}` /
      `{% block %}`) e rotas nomeadas (`{% url %}`)
- [x] `{% csrf_token %}` em todos os formulários POST
- [x] `get_object_or_404` e `.gitignore` protegendo
      `venv/`, `db.sqlite3` e `.env`
- [x] PEP 8: 4 espaços, `snake_case`, `PascalCase`
- [x] Docstrings nas classes e funções principais
- [x] Testes `TestCase` passando em `python manage.py test`
- [x] `README.md` explicando sistema, models e comandos

O registro do uso de IA está em `DIARIO_IA.md`.
