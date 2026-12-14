"""Testes automatizados (django.test.TestCase).

Validam os models relacionados e as principais views,
incluindo o comportamento sem erro 500 ao tentar excluir
um registro protegido por PROTECT.
"""

from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from .models import Emprestimo, Leitor, Livro


class BibliotecaBaseTestCase(TestCase):
    """Dados de apoio reutilizados pelos testes."""

    def setUp(self):
        """Cria livro, leitor e empréstimo de exemplo."""
        self.livro = Livro.objects.create(
            titulo="Dom Casmurro", autor="Machado de Assis",
            isbn="9788535902778", ano_publicacao=1899,
            quantidade_total=3,
        )
        self.leitor = Leitor.objects.create(
            nome="Ana Silva", email="ana@example.com",
            telefone="62999990000", matricula="2026001",
        )
        self.emprestimo = Emprestimo.objects.create(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=date(2026, 12, 1),
            data_devolucao_prevista=date(2026, 12, 15),
            status=Emprestimo.Status.EMPRESTADO,
        )


class ModelTests(BibliotecaBaseTestCase):
    """Testes dos models e do relacionamento entre eles."""

    def test_str_dos_models(self):
        """__str__ precisa ser legível nos três models."""
        self.assertIn("Dom Casmurro", str(self.livro))
        self.assertIn("Ana Silva", str(self.leitor))
        self.assertIn("Dom Casmurro", str(self.emprestimo))
        self.assertIn("Ana Silva", str(self.emprestimo))

    def test_relacionamento_foreignkey(self):
        """Emprestimo liga Livro e Leitor (related_name)."""
        self.assertEqual(self.emprestimo.livro, self.livro)
        self.assertEqual(self.emprestimo.leitor, self.leitor)
        self.assertEqual(self.livro.emprestimos.count(), 1)
        self.assertEqual(self.leitor.emprestimos.count(), 1)

    def test_protect_impede_excluir_historico(self):
        """PROTECT bloqueia apagar livro/leitor com empréstimo."""
        with self.assertRaises(ProtectedError):
            self.livro.delete()
        with self.assertRaises(ProtectedError):
            self.leitor.delete()

    def test_status_com_choices(self):
        """Status só aceita os valores definidos em choices."""
        self.assertEqual(
            self.emprestimo.get_status_display(), "Emprestado",
        )
        self.assertIn(
            Emprestimo.Status.DEVOLVIDO,
            Emprestimo.Status.values,
        )

    def test_validacao_data_prevista_antes_do_emprestimo(self):
        """Devolução prevista anterior ao empréstimo é inválida."""
        emprestimo = Emprestimo(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=date(2026, 12, 10),
            data_devolucao_prevista=date(2026, 12, 1),
        )
        with self.assertRaises(ValidationError):
            emprestimo.full_clean()

    def test_devolvido_exige_data_real(self):
        """Marcar como devolvido exige a data real."""
        emprestimo = Emprestimo(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=date(2026, 12, 1),
            data_devolucao_prevista=date(2026, 12, 15),
            status=Emprestimo.Status.DEVOLVIDO,
        )
        with self.assertRaises(ValidationError):
            emprestimo.full_clean()

    def test_esta_atrasado(self):
        """Empréstimo vencido e não devolvido está atrasado."""
        ontem = date.today() - timedelta(days=1)
        emprestimo = Emprestimo(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=ontem - timedelta(days=7),
            data_devolucao_prevista=ontem,
            status=Emprestimo.Status.EMPRESTADO,
        )
        self.assertTrue(emprestimo.esta_atrasado)

    def test_livro_ano_futuro_e_quantidade_zero_invalidos(self):
        """Ano no futuro e zero exemplares são inválidos."""
        livro = Livro(
            titulo="Futuro", autor="Alguém",
            ano_publicacao=date.today().year + 1,
            quantidade_total=0,
        )
        with self.assertRaises(ValidationError):
            livro.full_clean()

    def test_sem_exemplar_disponivel_nao_empresta(self):
        """Com todos os exemplares emprestados, bloqueia."""
        self.livro.quantidade_total = 1
        self.livro.save()
        emprestimo = Emprestimo(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=date(2026, 12, 2),
            data_devolucao_prevista=date(2026, 12, 16),
        )
        with self.assertRaises(ValidationError):
            emprestimo.full_clean()

    def test_livro_inativo_nao_empresta(self):
        """Livro inativo não pode sair em novo empréstimo."""
        self.livro.ativo = False
        self.livro.save()
        emprestimo = Emprestimo(
            livro=self.livro, leitor=self.leitor,
            data_emprestimo=date(2026, 12, 2),
            data_devolucao_prevista=date(2026, 12, 16),
        )
        with self.assertRaises(ValidationError):
            emprestimo.full_clean()


class ViewTests(BibliotecaBaseTestCase):
    """Testes das views principais (listagem, CRUD, 404)."""

    def test_home_e_listagens_retornam_200(self):
        """Home e listagens abrem sem erro."""
        for nome in (
            "biblioteca:home",
            "biblioteca:livro_list",
            "biblioteca:leitor_list",
            "biblioteca:emprestimo_list",
        ):
            resposta = self.client.get(reverse(nome))
            self.assertEqual(resposta.status_code, 200, nome)

    def test_busca_na_listagem_de_livros(self):
        """A busca filtra pelo título do livro."""
        resposta = self.client.get(
            reverse("biblioteca:livro_list"), {"q": "Casmurro"},
        )
        self.assertContains(resposta, "Dom Casmurro")
        resposta = self.client.get(
            reverse("biblioteca:livro_list"), {"q": "inexistente"},
        )
        self.assertNotContains(resposta, "Dom Casmurro")

    def test_criar_livro_pela_view(self):
        """POST válido cadastra o livro e redireciona."""
        resposta = self.client.post(
            reverse("biblioteca:livro_create"),
            {
                "titulo": "Memórias Póstumas",
                "autor": "Machado de Assis",
                "isbn": "",
                "ano_publicacao": "1881",
                "quantidade_total": "2",
                "ativo": "on",
            },
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(
            Livro.objects.filter(
                titulo="Memórias Póstumas",
            ).exists()
        )

    def test_criar_emprestimo_pela_view(self):
        """POST válido cria empréstimo ligando livro e leitor."""
        resposta = self.client.post(
            reverse("biblioteca:emprestimo_create"),
            {
                "livro": self.livro.pk,
                "leitor": self.leitor.pk,
                "data_emprestimo": "2026-12-02",
                "data_devolucao_prevista": "2026-12-16",
                "data_devolucao_real": "",
                "status": "EMPRESTADO",
                "observacoes": "",
            },
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(Emprestimo.objects.count(), 2)

    def test_formulario_invalido_nao_gera_500(self):
        """POST inválido volta ao formulário com erro (200)."""
        resposta = self.client.post(
            reverse("biblioteca:emprestimo_create"),
            {
                "livro": self.livro.pk,
                "leitor": self.leitor.pk,
                "data_emprestimo": "2026-12-10",
                "data_devolucao_prevista": "2026-12-01",
                "data_devolucao_real": "",
                "status": "EMPRESTADO",
                "observacoes": "",
            },
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Emprestimo.objects.count(), 1)

    def test_detalhe_inexistente_retorna_404(self):
        """get_object_or_404 responde 404, não 500."""
        resposta = self.client.get(
            reverse("biblioteca:livro_detail", args=[99999]),
        )
        self.assertEqual(resposta.status_code, 404)

    def test_excluir_livro_protegido_nao_gera_500(self):
        """Excluir livro com empréstimo mostra aviso e mantém."""
        resposta = self.client.post(
            reverse("biblioteca:livro_delete", args=[self.livro.pk]),
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(
            Livro.objects.filter(pk=self.livro.pk).exists()
        )

    def test_editar_e_excluir_emprestimo(self):
        """Edição registra devolução e exclusão funciona."""
        resposta = self.client.post(
            reverse(
                "biblioteca:emprestimo_update",
                args=[self.emprestimo.pk],
            ),
            {
                "livro": self.livro.pk,
                "leitor": self.leitor.pk,
                "data_emprestimo": "2026-12-01",
                "data_devolucao_prevista": "2026-12-15",
                "data_devolucao_real": "2026-12-10",
                "status": "DEVOLVIDO",
                "observacoes": "Devolvido em bom estado.",
            },
        )
        self.assertEqual(resposta.status_code, 302)
        self.emprestimo.refresh_from_db()
        self.assertEqual(
            self.emprestimo.status, Emprestimo.Status.DEVOLVIDO,
        )
        resposta = self.client.post(
            reverse(
                "biblioteca:emprestimo_delete",
                args=[self.emprestimo.pk],
            ),
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(Emprestimo.objects.count(), 0)
