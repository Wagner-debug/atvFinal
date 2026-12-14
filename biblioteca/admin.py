"""Registro dos models no Django Admin (apoio à conferência)."""

from django.contrib import admin

from .models import Emprestimo, Leitor, Livro


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    """Admin de Livro."""

    list_display = ["titulo", "autor", "quantidade_total", "ativo"]
    search_fields = ["titulo", "autor", "isbn"]


@admin.register(Leitor)
class LeitorAdmin(admin.ModelAdmin):
    """Admin de Leitor."""

    list_display = ["nome", "email", "matricula"]
    search_fields = ["nome", "email", "matricula"]


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    """Admin de Emprestimo."""

    list_display = [
        "livro", "leitor", "data_emprestimo",
        "data_devolucao_prevista", "status",
    ]
    list_filter = ["status"]
