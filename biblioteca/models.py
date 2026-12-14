"""Models do sistema de Biblioteca / Empréstimos.

Três models relacionados:
- Livro: o item que pode ser emprestado.
- Leitor: a pessoa que pega o livro emprestado.
- Emprestimo: liga um Livro a um Leitor (duas ForeignKeys).
"""

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Livro(models.Model):
    """Um livro do acervo da biblioteca."""

    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    isbn = models.CharField(
        max_length=20, unique=True, blank=True, null=True,
        help_text="Opcional. Se informado, precisa ser único.",
    )
    ano_publicacao = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Opcional. Exemplo: 2024.",
    )
    quantidade_total = models.PositiveIntegerField(
        default=1,
        help_text="Quantos exemplares existem no acervo.",
    )
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Ordenação padrão da listagem."""

        ordering = ["titulo"]

    def __str__(self):
        """Representação legível do livro."""
        return f"{self.titulo} - {self.autor}"

    def clean(self):
        """Valida ano e quantidade para não salvar livro incoerente."""
        super().clean()
        # ISBN vazio vira None: assim vários livros sem ISBN
        # não brigam com a regra de ISBN único.
        if self.isbn is not None:
            self.isbn = self.isbn.strip() or None
        erros = {}
        if (
            self.ano_publicacao
            and self.ano_publicacao > timezone.localdate().year
        ):
            erros["ano_publicacao"] = (
                "O ano de publicação não pode ser no futuro."
            )
        if self.quantidade_total is not None and (
            self.quantidade_total < 1
        ):
            erros["quantidade_total"] = (
                "A quantidade de exemplares precisa ser "
                "pelo menos 1."
            )
        if erros:
            raise ValidationError(erros)


class Leitor(models.Model):
    """Uma pessoa cadastrada para pegar livros emprestados."""

    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    matricula = models.CharField(max_length=30, unique=True)
    data_cadastro = models.DateField(auto_now_add=True)

    class Meta:
        """Ordenação padrão da listagem."""

        ordering = ["nome"]

    def __str__(self):
        """Representação legível do leitor."""
        return f"{self.nome} ({self.matricula})"


class Emprestimo(models.Model):
    """Empréstimo de um Livro para um Leitor.

    As duas ForeignKeys usam on_delete=PROTECT: assim, apagar um
    Livro ou um Leitor que já tem empréstimo é bloqueado, e o
    histórico de empréstimos não some junto (ao contrário de
    CASCADE, que apagaria o histórico).
    """

    class Status(models.TextChoices):
        """Situações possíveis de um empréstimo (choices)."""

        EMPRESTADO = "EMPRESTADO", "Emprestado"
        DEVOLVIDO = "DEVOLVIDO", "Devolvido"
        ATRASADO = "ATRASADO", "Atrasado"

    livro = models.ForeignKey(
        Livro, on_delete=models.PROTECT, related_name="emprestimos",
    )
    leitor = models.ForeignKey(
        Leitor, on_delete=models.PROTECT, related_name="emprestimos",
    )
    data_emprestimo = models.DateField(default=timezone.localdate)
    data_devolucao_prevista = models.DateField()
    data_devolucao_real = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.EMPRESTADO,
    )
    observacoes = models.TextField(blank=True)

    class Meta:
        """Empréstimos mais recentes primeiro."""

        ordering = ["-data_emprestimo", "-id"]

    def __str__(self):
        """Representação legível do empréstimo."""
        return (
            f"{self.livro.titulo} para {self.leitor.nome} "
            f"em {self.data_emprestimo:%d/%m/%Y}"
        )

    @property
    def esta_atrasado(self):
        """True se passou do prazo e ainda não foi devolvido."""
        if self.status == self.Status.DEVOLVIDO:
            return False
        return self.data_devolucao_prevista < timezone.localdate()

    def clean(self):
        """Valida as datas para não salvar empréstimo incoerente."""
        super().clean()
        erros = {}
        if self.data_emprestimo and self.data_devolucao_prevista:
            if self.data_devolucao_prevista < self.data_emprestimo:
                erros["data_devolucao_prevista"] = (
                    "A devolução prevista não pode ser antes "
                    "do empréstimo."
                )
        if self.data_emprestimo and self.data_devolucao_real:
            if self.data_devolucao_real < self.data_emprestimo:
                erros["data_devolucao_real"] = (
                    "A devolução real não pode ser antes "
                    "do empréstimo."
                )
        if (
            self.status == self.Status.DEVOLVIDO
            and not self.data_devolucao_real
        ):
            erros["data_devolucao_real"] = (
                "Informe a data de devolução real ao marcar "
                "como devolvido."
            )
        if (
            self.data_devolucao_real
            and self.status != self.Status.DEVOLVIDO
        ):
            erros["status"] = (
                "Se a devolução real foi informada, o status "
                "precisa ser Devolvido."
            )
        # Livro inativo ou sem exemplar livre não pode ser
        # emprestado. Devolução de empréstimo antigo continua
        # permitida, porque o status é Devolvido.
        if self.livro_id and self.status != self.Status.DEVOLVIDO:
            if not self.livro.ativo:
                erros["livro"] = (
                    "Este livro está inativo e não pode "
                    "ser emprestado."
                )
            else:
                em_aberto = Emprestimo.objects.filter(
                    livro_id=self.livro_id,
                ).exclude(
                    status=self.Status.DEVOLVIDO,
                )
                if self.pk:
                    em_aberto = em_aberto.exclude(pk=self.pk)
                if em_aberto.count() >= self.livro.quantidade_total:
                    erros["livro"] = (
                        "Não há exemplar disponível deste livro: "
                        "todos estão emprestados."
                    )
        if erros:
            raise ValidationError(erros)
