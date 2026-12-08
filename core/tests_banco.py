"""Persistência, rastreabilidade e integridade do banco."""
from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone

from agendamento.models import Reserva
from core.auditoria import como_usuario
from core.models import (
    Cidade, CodigoVerificacao, Endereco, Estado, Hub,
    RegistroAuditoria, Usuario, UsuarioBase, UsuarioHub,
)
from core.management.commands.limpar_tokens_expirados import limpar_tokens_expirados
from empresa.models import Empresa
from eventos.models import Evento
from vagas.models import UsuarioVaga, Vagas


class BaseBancoTest(TestCase):
    def setUp(self):
        self.estado = Estado.objects.create(nome_estado='Minas Gerais', sigla_estado='MG')
        self.cidade = Cidade.objects.create(nome_cidade='Piumhi', estado_cidade=self.estado)
        self.admin = UsuarioBase.objects.create_superuser(
            email='admin@test.com', nome='Admin', tipo='admin', password='x')
        self.user_emp = UsuarioBase.objects.create_user(
            email='emp@test.com', nome='Emp', tipo='empresa', password='x')
        self.empresa = Empresa.objects.create(
            user=self.user_emp, nomefantasia='Emp', cnpj='11222333000144',
            cidade=self.cidade, estado=self.estado)
        self.user_cand = UsuarioBase.objects.create_user(
            email='cand@test.com', nome='Cand', tipo='usuario', password='x')
        self.endereco = Endereco.objects.create(
            cep='37925000', rua='Rua', bairro='Centro', numero='1',
            cidade=self.cidade, estado=self.estado)
        self.usuario = Usuario.objects.create(
            user=self.user_cand, data_nascimento=date(2000, 1, 1), genero='-',
            estado_civil='-', nacionalidade='-', telefone='-', endereco=self.endereco)


class RastreioTest(BaseBancoTest):
    def test_preenche_autoria_com_usuario_atual(self):
        with como_usuario(self.admin):
            hub = Hub.objects.create(nome_hub='Hub A', descricao_hub='d')
        self.assertEqual(hub.criado_por, self.admin)
        self.assertEqual(hub.atualizado_por, self.admin)
        self.assertIsNotNone(hub.criado_em)

        with como_usuario(self.user_emp):
            hub.descricao_hub = 'nova'
            hub.save(update_fields=['descricao_hub'])
        hub.refresh_from_db()
        self.assertEqual(hub.criado_por, self.admin)
        self.assertEqual(hub.atualizado_por, self.user_emp)

    def test_auditoria_registra_alteracao_com_diferenca(self):
        vaga = Vagas.objects.create(cargo_vaga='Dev', empresa=self.empresa)
        with como_usuario(self.admin):
            vaga.status = 'inativa'
            vaga.save()
        # Outros sinais (matching) também salvam a vaga; pega o registro do status.
        registro = next(
            r for r in RegistroAuditoria.objects.filter(
                object_id=str(vaga.pk), acao=RegistroAuditoria.ACAO_ALTERACAO)
            if 'status' in r.alteracoes
        )
        self.assertEqual(registro.alteracoes['status'], ['ativa', 'inativa'])
        self.assertEqual(registro.usuario, self.admin)

    def test_auditoria_nao_guarda_senha(self):
        self.user_cand.set_password('outra')
        self.user_cand.save()
        for registro in RegistroAuditoria.objects.all():
            self.assertNotIn('password', registro.alteracoes)


class PersistenciaTest(BaseBancoTest):
    def test_vaga_com_candidatura_nao_pode_ser_apagada(self):
        vaga = Vagas.objects.create(cargo_vaga='Dev', empresa=self.empresa)
        UsuarioVaga.objects.create(vaga=vaga, usuario=self.usuario)
        with self.assertRaises(ProtectedError):
            vaga.delete()

    def test_soft_delete_de_evento_esconde_mas_preserva(self):
        evento = Evento.objects.create(nome_evento='E')
        evento.isActive = False
        evento.save()
        self.assertFalse(Evento.objects.filter(pk=evento.pk).exists())
        self.assertTrue(Evento.todos.filter(pk=evento.pk).exists())

    def test_apagar_usuario_remove_endereco(self):
        usuario = Usuario.objects.get(pk=self.user_cand.pk)
        UsuarioVaga.objects.all().delete()
        usuario.delete()
        self.assertFalse(Endereco.objects.filter(pk=self.endereco.pk).exists())

    def test_apagar_endereco_nao_apaga_usuario(self):
        self.endereco.delete()
        self.assertTrue(Usuario.objects.filter(pk=self.user_cand.pk).exists())


class ConstraintsTest(BaseBancoTest):
    def test_candidatura_unica(self):
        vaga = Vagas.objects.create(cargo_vaga='Dev', empresa=self.empresa)
        UsuarioVaga.objects.create(vaga=vaga, usuario=self.usuario)
        with self.assertRaises(IntegrityError), transaction.atomic():
            UsuarioVaga.objects.create(vaga=vaga, usuario=self.usuario)

    def test_usuario_hub_unico(self):
        hub = Hub.objects.create(nome_hub='Hub A', descricao_hub='d')
        UsuarioHub.objects.create(usuario=self.usuario, hub=hub)
        with self.assertRaises(IntegrityError), transaction.atomic():
            UsuarioHub.objects.create(usuario=self.usuario, hub=hub)

    def test_cnpj_unico_mas_vazio_repetivel(self):
        outro = UsuarioBase.objects.create_user(
            email='o@test.com', nome='O', tipo='empresa', password='x')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Empresa.objects.create(user=outro, cnpj='11222333000144',
                                   cidade=self.cidade, estado=self.estado)
        self.empresa.cnpj = ''
        self.empresa.save()
        Empresa.objects.create(user=outro, cnpj='', cidade=self.cidade, estado=self.estado)

    def test_reserva_fim_antes_do_inicio(self):
        agora = timezone.now()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Reserva.objects.create(usuario=self.user_cand, sala='fast',
                                   inicio=agora, fim=agora - timedelta(hours=1))

    def test_evento_fim_antes_do_inicio(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Evento.objects.create(nome_evento='E', data_evento_inicio=date(2026, 5, 2),
                                  data_evento_fim=date(2026, 5, 1))


class ManutencaoTest(BaseBancoTest):
    def test_limpa_codigos_expirados(self):
        agora = timezone.now()
        CodigoVerificacao.objects.create(usuario=self.user_cand, codigo_hash='a',
                                         expira_em=agora - timedelta(days=2))
        valido = CodigoVerificacao.objects.create(usuario=self.user_cand, codigo_hash='b',
                                                  expira_em=agora + timedelta(minutes=5))
        codigos, _ = limpar_tokens_expirados()
        self.assertEqual(codigos, 1)
        self.assertEqual(list(CodigoVerificacao.objects.all()), [valido])
