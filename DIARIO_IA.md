# Diário de Bordo — Uso Racional e Crítico de IA

**Estudante:** Wagner Costa Guedes
**Tema:** Biblioteca / Empréstimos
**Desafio:** Individual N3 — Django + Templates HTML

O uso de IA foi como ferramenta de apoio. Em cada etapa eu
analisei a sugestão, identifiquei riscos ou falhas e decidi
o que manter, corrigir ou adaptar, para conseguir explicar
o código na defesa.

| Nº | Etapa / Arquivo | Prompt enviado à IA | Sugestão da IA (resumo) | Decisão / alteração do aluno (o que manteve, corrigiu ou adaptou e por quê) |
|---|---|---|---|---|
| 1 | `biblioteca/models.py` — models e relacionamento | "Crie os models Django para uma biblioteca com Livro, Leitor e Emprestimo ligado aos dois com ForeignKey." | Sugeriu `on_delete=CASCADE` nas ForeignKeys e um campo de texto livre para o status do empréstimo. | **Corrigi:** troquei `CASCADE` por `PROTECT`, porque com `CASCADE` apagar um livro ou leitor apagaria também todo o histórico de empréstimos. Também troquei o texto livre por `choices` (`Status` com Emprestado/Devolvido/Atrasado) para evitar erro de digitação e facilitar o filtro na listagem. Mantive o `__str__` legível nos três models. |
| 2 | `biblioteca/views.py` e templates — CRUD e segurança | "Monte o CRUD de Livro, Leitor e Emprestimo com templates Bootstrap, formulários e mensagens de feedback." | Sugeriu views com `ModelForm`, `get_object_or_404`, `{% csrf_token %}` nos formulários POST, herança de `base.html` e `django.contrib.messages`. | **Mantive a estrutura, com adaptação:** percebi que excluir um livro/leitor com empréstimo levantaria `ProtectedError` e geraria erro 500, então pedi para tratar essa exceção na exclusão e mostrar uma mensagem de aviso mantendo o registro. Também adicionei busca nas listagens e filtro por status nos empréstimos, que o cronograma pedia no Encontro 35. |
| 3 | `biblioteca/models.py` (`clean()`) e `biblioteca/tests.py` | "Como valido as datas do empréstimo e testo os models e uma view com TestCase?" | Sugeriu validar no método `clean()` do model (devolução antes do empréstimo) e testes com `django.test.TestCase` para models e views. | **Adaptei:** além da data prevista, incluí a regra de que status "Devolvido" exige a data de devolução real, porque senão o histórico ficava incompleto. Nos testes, acrescentei o caso de excluir livro protegido e o de formulário inválido, para provar que o sistema responde com aviso/erro de formulário e não com erro 500. Rodei `python manage.py test` e conferi que tudo passa antes de entregar. |
| 4 | `README.md`, `.gitignore` e organização do projeto | "Organize o README, o .gitignore e a estrutura do projeto para entregar no GitHub." | Sugeriu README com sistema, models e comandos de execução, e `.gitignore` com `venv/`, `db.sqlite3`, `.env` e `__pycache__/`. | **Mantive e conferi:** verifiquei que nenhum arquivo local (banco, ambiente virtual, `.env`) entra no repositório e que os comandos do README (`venv`, `pip install -r requirements.txt`, `migrate`, `runserver`, `test`) são exatamente os que eu uso para rodar e demonstrar o sistema na defesa. |
