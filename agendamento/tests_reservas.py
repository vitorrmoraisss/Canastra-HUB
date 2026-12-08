"""Edição, cancelamento e representação de reservas."""
from datetime import datetime, timedelta, timezone as dt_timezone
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from agendamento.models import Reserva
from core.models import UsuarioBase

INICIO_UTC = datetime(2030, 3, 4, 13, 0, tzinfo=dt_timezone.utc)  # 10:00 em São Paulo


@patch('agendamento.views.GoogleAgendaService.atualizar_checkin_google', return_value=None)
@patch('agendamento.views.GoogleAgendaService.enviar_para_google', return_value=(None, None))
class ReservaAdminTest(TestCase):
    def setUp(self):
        self.usuario = UsuarioBase.objects.create_user(
            email='ana@example.com', nome='Ana Souza', tipo='usuario', password='SenhaForte123'
        )
        self.admin = UsuarioBase.objects.create_user(
            email='admin@example.com', nome='Admin', tipo='admin', password='SenhaForte123'
        )
        self.admin.is_admin = True
        self.admin.save()
        self.reserva = Reserva.objects.create(
            usuario=self.usuario, sala='treinamentos', inicio=INICIO_UTC,
            fim=INICIO_UTC + timedelta(minutes=50), finalidade='Original',
            empresa_projeto='Projeto X', aprovado_hub='N/A', aprovado_professor='N/A',
        )
        self.client.force_login(self.admin)
        sessao = self.client.session
        sessao['perfil'] = 'admin'
        sessao.save()

    def test_str_usa_nome_do_usuario(self, *_):
        self.assertIn('Ana Souza', str(self.reserva))

    def test_editar_salva_campos_descritivos(self, enviar, _):
        self.client.post(reverse('agendamento:editar_reserva', args=[self.reserva.id]), {
            'sala': 'treinamentos', 'data_reserva': '2030-03-04', 'bloco_horario': '14:00-14:50',
            'empresa_projeto': 'Projeto Y', 'finalidade': 'Nova finalidade',
            'quantidade_pessoas': '7', 'equipamentos': 'Projetor', 'observacoes': 'Obs',
        })
        self.reserva.refresh_from_db()
        self.assertEqual(self.reserva.empresa_projeto, 'Projeto Y')
        self.assertEqual(self.reserva.finalidade, 'Nova finalidade')
        self.assertEqual(self.reserva.quantidade_pessoas, 7)
        self.assertEqual(self.reserva.equipamentos, 'Projetor')
        self.assertEqual(self.reserva.observacoes, 'Obs')
        self.assertEqual(enviar.call_args.kwargs['dados_extras']['finalidade'], 'Nova finalidade')

    def test_cancelar_exige_post(self, *_):
        url = reverse('agendamento:excluir_reserva', args=[self.reserva.id])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.reserva.refresh_from_db()
        self.assertEqual(self.reserva.status, 'cancelada')
