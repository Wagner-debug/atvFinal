"""Formulários (ModelForms) do sistema de biblioteca.

Usar ModelForm faz o Django validar os campos (obrigatório,
e-mail, datas etc.) e mostrar o erro no formulário, em vez de
gerar erro 500.
"""

from django import forms

from .models import Emprestimo, Leitor, Livro


def _aplicar_bootstrap(form):
    """Adiciona as classes do Bootstrap 5 aos campos do form."""
    for campo in form.fields.values():
        classe = campo.widget.attrs.get("class", "")
        if isinstance(campo.widget, forms.CheckboxInput):
            campo.widget.attrs["class"] = f"{classe} form-check-input"
        elif isinstance(campo.widget, forms.Select):
            campo.widget.attrs["class"] = f"{classe} form-select"
        else:
            campo.widget.attrs["class"] = f"{classe} form-control"


class LivroForm(forms.ModelForm):
    """Cadastro e edição de Livro."""

    class Meta:
        """Campos exibidos no formulário de Livro."""

        model = Livro
        fields = [
            "titulo", "autor", "isbn", "ano_publicacao",
            "quantidade_total", "ativo",
        ]

    def __init__(self, *args, **kwargs):
        """Aplica o estilo do Bootstrap ao formulário."""
        super().__init__(*args, **kwargs)
        _aplicar_bootstrap(self)


class LeitorForm(forms.ModelForm):
    """Cadastro e edição de Leitor."""

    class Meta:
        """Campos exibidos no formulário de Leitor."""

        model = Leitor
        fields = ["nome", "email", "telefone", "matricula"]

    def __init__(self, *args, **kwargs):
        """Aplica o estilo do Bootstrap ao formulário."""
        super().__init__(*args, **kwargs)
        _aplicar_bootstrap(self)


class EmprestimoForm(forms.ModelForm):
    """Cadastro e edição de Emprestimo."""

    class Meta:
        """Campos exibidos, com inputs de data do navegador."""

        model = Emprestimo
        fields = [
            "livro", "leitor", "data_emprestimo",
            "data_devolucao_prevista", "data_devolucao_real",
            "status", "observacoes",
        ]
        widgets = {
            "data_emprestimo": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d",
            ),
            "data_devolucao_prevista": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d",
            ),
            "data_devolucao_real": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d",
            ),
            "observacoes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        """Aplica Bootstrap e formato de data aceito no input."""
        super().__init__(*args, **kwargs)
        for nome in (
            "data_emprestimo",
            "data_devolucao_prevista",
            "data_devolucao_real",
        ):
            self.fields[nome].input_formats = ["%Y-%m-%d"]
        _aplicar_bootstrap(self)
