"""Rotas nomeadas do app biblioteca (usadas com {% url %})."""

from django.urls import path

from . import views

app_name = "biblioteca"

urlpatterns = [
    path("", views.home, name="home"),
    # Livros
    path("livros/", views.livro_list, name="livro_list"),
    path("livros/novo/", views.livro_create, name="livro_create"),
    path("livros/<int:pk>/", views.livro_detail,
         name="livro_detail"),
    path("livros/<int:pk>/editar/", views.livro_update,
         name="livro_update"),
    path("livros/<int:pk>/excluir/", views.livro_delete,
         name="livro_delete"),
    # Leitores
    path("leitores/", views.leitor_list, name="leitor_list"),
    path("leitores/novo/", views.leitor_create,
         name="leitor_create"),
    path("leitores/<int:pk>/", views.leitor_detail,
         name="leitor_detail"),
    path("leitores/<int:pk>/editar/", views.leitor_update,
         name="leitor_update"),
    path("leitores/<int:pk>/excluir/", views.leitor_delete,
         name="leitor_delete"),
    # Empréstimos
    path("emprestimos/", views.emprestimo_list,
         name="emprestimo_list"),
    path("emprestimos/novo/", views.emprestimo_create,
         name="emprestimo_create"),
    path("emprestimos/<int:pk>/", views.emprestimo_detail,
         name="emprestimo_detail"),
    path("emprestimos/<int:pk>/editar/",
         views.emprestimo_update, name="emprestimo_update"),
    path("emprestimos/<int:pk>/excluir/",
         views.emprestimo_delete, name="emprestimo_delete"),
]
