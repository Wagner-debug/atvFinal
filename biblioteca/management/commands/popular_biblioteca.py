"""Comando para popular a biblioteca com dados de exemplo.

Uso:
    python manage.py popular_biblioteca

Cria livros, leitores e empréstimos de demonstração para o
sistema não abrir zerado na apresentação: há livros
disponíveis, livros em uso (emprestados), um empréstimo
atrasado, empréstimos já devolvidos e um livro inativo
(bloqueado para empréstimo).

As datas são calculadas a partir do dia em que o comando
roda, então o empréstimo atrasado continua atrasado e o
emprestado continua dentro do prazo em qualquer data.

O comando pode ser rodado mais de uma vez: ele atualiza os
registros de exemplo em vez de duplicá-los.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from biblioteca.models import Emprestimo, Leitor, Livro


LIVROS = [
    # (título, autor, ano, quantidade, ativo)
    ("Dom Casmurro", "Machado de Assis", 1899, 3, True),
    ("O Pequeno Príncipe", "Antoine de Saint-Exupéry", 1943, 2, True),
    ("1984", "George Orwell", 1949, 2, True),
    ("Clean Code", "Robert C. Martin", 2008, 1, True),
    (
        "Harry Potter e a Pedra Filosofal",
        "J. K. Rowling",
        1997,
        4,
        True,
    ),
    (
        "Algoritmos: Teoria e Prática",
        "Thomas H. Cormen",
        2009,
        2,
        True,
    ),
    (
        "O Senhor dos Anéis: A Sociedade do Anel",
        "J. R. R. Tolkien",
        1954,
        1,
        False,  # inativo: bloqueado para empréstimo
    ),
]

LEITORES = [
    # (nome, e-mail, telefone, matrícula)
    (
        "Ana Souza",
        "ana.souza@exemplo.com",
        "(62) 90000-0001",
        "2026001",
    ),
    (
        "Bruno Lima",
        "bruno.lima@exemplo.com",
        "(62) 90000-0002",
        "2026002",
    ),
    (
        "Carla Mendes",
        "carla.mendes@exemplo.com",
        "(62) 90000-0003",
        "2026003",
    ),
    (
        "Diego Rocha",
        "diego.rocha@exemplo.com",
        "(62) 90000-0004",
        "2026004",
    ),
    (
        "Elisa Ferreira",
        "elisa.ferreira@exemplo.com",
        "(62) 90000-0005",
        "2026005",
    ),
]


class Command(BaseCommand):
    """Popula o banco com dados de exemplo da biblioteca."""

    help = (
        "Cria livros, leitores e empréstimos de exemplo "
        "(disponíveis, em uso, atrasado, devolvidos e "
        "bloqueado) para demonstração."
    )

    def handle(self, *args, **options):
        """Cria ou atualiza os registros de exemplo."""
        hoje = timezone.localdate()

        livros = {}
        for titulo, autor, ano, quantidade, ativo in LIVROS:
            livro, _ = Livro.objects.update_or_create(
                titulo=titulo,
                autor=autor,
                defaults={
                    "ano_publicacao": ano,
                    "quantidade_total": quantidade,
                    "ativo": ativo,
                },
            )
            livros[titulo] = livro

        leitores = {}
        for nome, email, telefone, matricula in LEITORES:
            leitor, _ = Leitor.objects.update_or_create(
                matricula=matricula,
                defaults={
                    "nome": nome,
                    "email": email,
                    "telefone": telefone,
                },
            )
            leitores[nome] = leitor

        # (livro, leitor, dias atrás do empréstimo,
        #  dias até a devolução prevista a partir de hoje,
        #  dias atrás da devolução real ou None, status, obs.)
        emprestimos = [
            (
                "Dom Casmurro",
                "Ana Souza",
                3,
                7,
                None,
                Emprestimo.Status.EMPRESTADO,
                "Exemplo: livro em uso, ainda há exemplares.",
            ),
            (
                "Clean Code",
                "Bruno Lima",
                5,
                2,
                None,
                Emprestimo.Status.EMPRESTADO,
                "Exemplo: único exemplar em uso, "
                "sem exemplar disponível.",
            ),
            (
                "1984",
                "Carla Mendes",
                20,
                -6,
                None,
                Emprestimo.Status.ATRASADO,
                "Exemplo: empréstimo atrasado.",
            ),
            (
                "O Pequeno Príncipe",
                "Diego Rocha",
                15,
                -8,
                9,
                Emprestimo.Status.DEVOLVIDO,
                "Exemplo: já devolvido, livro disponível.",
            ),
            (
                "Algoritmos: Teoria e Prática",
                "Elisa Ferreira",
                30,
                -16,
                17,
                Emprestimo.Status.DEVOLVIDO,
                "Exemplo: já devolvido, livro disponível.",
            ),
        ]

        for (
            titulo,
            nome,
            dias_atras,
            dias_prevista,
            dias_real,
            status,
            observacoes,
        ) in emprestimos:
            emprestimo, _ = Emprestimo.objects.update_or_create(
                livro=livros[titulo],
                leitor=leitores[nome],
                defaults={
                    "data_emprestimo": hoje - timedelta(
                        days=dias_atras,
                    ),
                    "data_devolucao_prevista": hoje + timedelta(
                        days=dias_prevista,
                    ),
                    "data_devolucao_real": (
                        hoje - timedelta(days=dias_real)
                        if dias_real is not None
                        else None
                    ),
                    "status": status,
                    "observacoes": observacoes,
                },
            )
            # Valida com as regras do model (clean()).
            emprestimo.full_clean()
            emprestimo.save()

        self.stdout.write(
            self.style.SUCCESS(
                "Biblioteca populada com dados de exemplo: "
                f"{Livro.objects.count()} livro(s), "
                f"{Leitor.objects.count()} leitor(es) e "
                f"{Emprestimo.objects.count()} empréstimo(s) "
                "no banco."
            )
        )
        self.stdout.write(
            "Situações criadas: livros disponíveis, livros "
            "em uso, 1 empréstimo atrasado, empréstimos "
            "devolvidos e 1 livro inativo (bloqueado)."
        )
