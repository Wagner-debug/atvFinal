"""Views do sistema de Biblioteca / Empréstimos.

CRUD completo de Livro, Leitor e Emprestimo, sempre com
get_object_or_404, ModelForms, {% csrf_token %} nos templates
e mensagens de feedback com django.contrib.messages.
"""

from django.contrib import messages
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EmprestimoForm, LeitorForm, LivroForm
from .models import Emprestimo, Leitor, Livro


def home(request):
    """Página inicial com os totais do sistema."""
    contexto = {
        "total_livros": Livro.objects.count(),
        "total_leitores": Leitor.objects.count(),
        "total_emprestimos": Emprestimo.objects.count(),
        # Em aberto = emprestado ou atrasado (não devolvido).
        "emprestimos_ativos": Emprestimo.objects.exclude(
            status=Emprestimo.Status.DEVOLVIDO,
        ).count(),
    }
    return render(request, "biblioteca/home.html", contexto)


def _salvar_formulario(request, form, mensagem, url_destino):
    """Salva um ModelForm válido ou devolve o form com erros."""
    if form.is_valid():
        form.save()
        messages.success(request, mensagem)
        return redirect(url_destino)
    messages.error(request, "Confira os erros do formulário.")
    return None


def _excluir(request, objeto, mensagem_ok, url_lista, titulo):
    """Exclui no POST, tratando PROTECT sem gerar erro 500."""
    if request.method == "POST":
        try:
            objeto.delete()
        except ProtectedError:
            messages.error(
                request,
                "Não foi possível excluir: existe empréstimo "
                "ligado a este registro (histórico protegido).",
            )
            return redirect(url_lista)
        messages.success(request, mensagem_ok)
        return redirect(url_lista)
    contexto = {"objeto": objeto, "titulo": titulo,
                "url_cancelar": url_lista}
    return render(
        request, "biblioteca/confirm_delete.html", contexto,
    )


# ------------------------------------------------------------------
# Livro
# ------------------------------------------------------------------

def livro_list(request):
    """Lista livros, com busca por título, autor ou ISBN."""
    busca = request.GET.get("q", "").strip()
    livros = Livro.objects.all()
    if busca:
        livros = livros.filter(
            Q(titulo__icontains=busca)
            | Q(autor__icontains=busca)
            | Q(isbn__icontains=busca)
        )
    contexto = {"livros": livros, "busca": busca}
    return render(request, "biblioteca/livro_list.html", contexto)


def livro_detail(request, pk):
    """Detalhe de um livro e seus empréstimos."""
    livro = get_object_or_404(Livro, pk=pk)
    contexto = {
        "livro": livro,
        "emprestimos": livro.emprestimos.select_related("leitor"),
    }
    return render(request, "biblioteca/livro_detail.html", contexto)


def livro_create(request):
    """Cadastra um novo livro."""
    form = LivroForm(request.POST or None)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Livro cadastrado com sucesso!",
            "biblioteca:livro_list",
        )
        if resposta:
            return resposta
    contexto = {"form": form, "titulo": "Cadastrar livro",
                "url_cancelar": "biblioteca:livro_list"}
    return render(request, "biblioteca/form.html", contexto)


def livro_update(request, pk):
    """Edita um livro existente."""
    livro = get_object_or_404(Livro, pk=pk)
    form = LivroForm(request.POST or None, instance=livro)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Livro atualizado com sucesso!",
            "biblioteca:livro_list",
        )
        if resposta:
            return resposta
    contexto = {"form": form, "titulo": f"Editar livro: {livro}",
                "url_cancelar": "biblioteca:livro_list"}
    return render(request, "biblioteca/form.html", contexto)


def livro_delete(request, pk):
    """Exclui um livro, se não houver empréstimo ligado."""
    livro = get_object_or_404(Livro, pk=pk)
    return _excluir(
        request, livro, "Livro excluído com sucesso!",
        "biblioteca:livro_list", f"Excluir livro: {livro}",
    )


# ------------------------------------------------------------------
# Leitor
# ------------------------------------------------------------------

def leitor_list(request):
    """Lista leitores, com busca por nome, e-mail ou matrícula."""
    busca = request.GET.get("q", "").strip()
    leitores = Leitor.objects.all()
    if busca:
        leitores = leitores.filter(
            Q(nome__icontains=busca)
            | Q(email__icontains=busca)
            | Q(matricula__icontains=busca)
        )
    contexto = {"leitores": leitores, "busca": busca}
    return render(request, "biblioteca/leitor_list.html", contexto)


def leitor_detail(request, pk):
    """Detalhe de um leitor e seus empréstimos."""
    leitor = get_object_or_404(Leitor, pk=pk)
    contexto = {
        "leitor": leitor,
        "emprestimos": leitor.emprestimos.select_related("livro"),
    }
    return render(request, "biblioteca/leitor_detail.html", contexto)


def leitor_create(request):
    """Cadastra um novo leitor."""
    form = LeitorForm(request.POST or None)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Leitor cadastrado com sucesso!",
            "biblioteca:leitor_list",
        )
        if resposta:
            return resposta
    contexto = {"form": form, "titulo": "Cadastrar leitor",
                "url_cancelar": "biblioteca:leitor_list"}
    return render(request, "biblioteca/form.html", contexto)


def leitor_update(request, pk):
    """Edita um leitor existente."""
    leitor = get_object_or_404(Leitor, pk=pk)
    form = LeitorForm(request.POST or None, instance=leitor)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Leitor atualizado com sucesso!",
            "biblioteca:leitor_list",
        )
        if resposta:
            return resposta
    contexto = {"form": form, "titulo": f"Editar leitor: {leitor}",
                "url_cancelar": "biblioteca:leitor_list"}
    return render(request, "biblioteca/form.html", contexto)


def leitor_delete(request, pk):
    """Exclui um leitor, se não houver empréstimo ligado."""
    leitor = get_object_or_404(Leitor, pk=pk)
    return _excluir(
        request, leitor, "Leitor excluído com sucesso!",
        "biblioteca:leitor_list", f"Excluir leitor: {leitor}",
    )


# ------------------------------------------------------------------
# Emprestimo
# ------------------------------------------------------------------

def emprestimo_list(request):
    """Lista empréstimos, com busca e filtro por status."""
    busca = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    emprestimos = Emprestimo.objects.select_related(
        "livro", "leitor",
    )
    if busca:
        emprestimos = emprestimos.filter(
            Q(livro__titulo__icontains=busca)
            | Q(leitor__nome__icontains=busca)
        )
    if status in Emprestimo.Status.values:
        emprestimos = emprestimos.filter(status=status)
    contexto = {
        "emprestimos": emprestimos,
        "busca": busca,
        "status_selecionado": status,
        "status_opcoes": Emprestimo.Status.choices,
    }
    return render(
        request, "biblioteca/emprestimo_list.html", contexto,
    )


def emprestimo_detail(request, pk):
    """Detalhe de um empréstimo."""
    emprestimo = get_object_or_404(
        Emprestimo.objects.select_related("livro", "leitor"), pk=pk,
    )
    contexto = {"emprestimo": emprestimo}
    return render(
        request, "biblioteca/emprestimo_detail.html", contexto,
    )


def emprestimo_create(request):
    """Cadastra um novo empréstimo ligando Livro e Leitor."""
    form = EmprestimoForm(request.POST or None)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Empréstimo cadastrado com sucesso!",
            "biblioteca:emprestimo_list",
        )
        if resposta:
            return resposta
    contexto = {"form": form, "titulo": "Cadastrar empréstimo",
                "url_cancelar": "biblioteca:emprestimo_list"}
    return render(request, "biblioteca/form.html", contexto)


def emprestimo_update(request, pk):
    """Edita um empréstimo (ex.: registrar a devolução)."""
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    form = EmprestimoForm(request.POST or None, instance=emprestimo)
    if request.method == "POST":
        resposta = _salvar_formulario(
            request, form, "Empréstimo atualizado com sucesso!",
            "biblioteca:emprestimo_list",
        )
        if resposta:
            return resposta
    contexto = {
        "form": form,
        "titulo": f"Editar empréstimo: {emprestimo}",
        "url_cancelar": "biblioteca:emprestimo_list",
    }
    return render(request, "biblioteca/form.html", contexto)


def emprestimo_delete(request, pk):
    """Exclui um empréstimo."""
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    return _excluir(
        request, emprestimo, "Empréstimo excluído com sucesso!",
        "biblioteca:emprestimo_list",
        f"Excluir empréstimo: {emprestimo}",
    )

