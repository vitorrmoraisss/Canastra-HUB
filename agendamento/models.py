from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db.models import F, Q

from core.auditoria import RastreavelModel

HORA_VALIDATORS = [MinValueValidator(0), MaxValueValidator(23)]


class ConfiguracaoAgendamento(RastreavelModel):
    email_hub = models.EmailField(
        "E-mail do HUB (Aprovações)", default="hub@canastra.com")
    email_professor_1 = models.EmailField(
        "E-mail Professor 1 (FAST)", default="prof1@canastra.com")
    email_professor_2 = models.EmailField(
        "E-mail Professor 2 (FAST)", default="prof2@canastra.com")
    horario_noturno_inicio = models.IntegerField(
        "Início Horário Noturno (0-23h)", default=18, validators=HORA_VALIDATORS)
    horario_noturno_fim = models.IntegerField(
        "Fim Horário Noturno (0-23h)", default=6, validators=HORA_VALIDATORS)

    class Meta:
        verbose_name = "Configuração de Agendamento"
        verbose_name_plural = "Configurações de Agendamento"
        constraints = [
            models.CheckConstraint(
                condition=Q(horario_noturno_inicio__gte=0, horario_noturno_inicio__lte=23)
                & Q(horario_noturno_fim__gte=0, horario_noturno_fim__lte=23),
                name='config_agendamento_horas_validas',
            ),
        ]

    def save(self, *args, **kwargs):
        self.pk = 1  # singleton, igual a ConfiguracaoSite
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        config, _ = cls.objects.get_or_create(id=1)
        return config


class Reserva(RastreavelModel):
    SALA_CHOICES = [
        ('treinamentos', 'Espaço de Treinamentos'),
        ('reunioes', 'Sala de Reuniões'),
        ('laboratorio', 'Laboratório de Práticas Gerais'),
        ('fast', 'FAST - Fábrica de Soluções Tecnológicas'),
    ]

    STATUS_CHOICES = [
        ('pendente_aprovacao', 'Aguardando Aprovação'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('nao_compareceu', 'Não Compareceu'),
    ]

    CHECKIN_CHOICES = [
        ('Pendente', 'Pendente'),
        ('CONFIRMADO', 'Confirmado'),
        ('USO DIRETO', 'Uso direto'),
        ('CANCELADA', 'Cancelada'),
    ]

    APROVACAO_CHOICES = [
        ('Pendente', 'Pendente'),
        ('Aprovado', 'Aprovado'),
        ('Rejeitado', 'Rejeitado'),
        ('N/A', 'N/A'),
    ]

    aprovado_hub = models.CharField(
        "Aprovado pelo HUB", max_length=20, choices=APROVACAO_CHOICES, default='N/A')
    aprovado_professor = models.CharField(
        "Aprovado por Professor", max_length=20, choices=APROVACAO_CHOICES, default='N/A')
    # Quem e quando decidiu cada aprovação (e-mail do aprovador configurado).
    aprovado_hub_por = models.EmailField(
        "Decisão do HUB por", blank=True, default='')
    aprovado_hub_em = models.DateTimeField(
        "Decisão do HUB em", blank=True, null=True)
    aprovado_professor_por = models.CharField(
        "Decisão do Professor por", max_length=255, blank=True, default='')
    aprovado_professor_em = models.DateTimeField(
        "Decisão do Professor em", blank=True, null=True)

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="Usuário",
        db_index=False,  # coberto por índice único/composto
    )
    sala = models.CharField(
        max_length=50, choices=SALA_CHOICES, verbose_name="Sala")
    inicio = models.DateTimeField(verbose_name="Data/Hora de Início")
    fim = models.DateTimeField(verbose_name="Data/Hora de Término")

    empresa_projeto = models.CharField(
        max_length=150, blank=True, null=True, default="Não informado", verbose_name="Empresa/Projeto")
    quantidade_pessoas = models.PositiveIntegerField(
        default=0, verbose_name="Quantidade de Pessoas")
    finalidade = models.CharField(
        max_length=255, blank=True, null=True, default="Não informado", verbose_name="Finalidade")
    equipamentos = models.TextField(
        blank=True, null=True, default="Não informado", verbose_name="Equipamentos")
    observacoes = models.TextField(
        blank=True, null=True, default="Não informado", verbose_name="Observações")

    status_checkin = models.CharField(
        max_length=50, choices=CHECKIN_CHOICES, default="Pendente", verbose_name="Status Check-in")
    hora_checkin = models.DateTimeField(
        blank=True, null=True, verbose_name="Hora Check-in")

    google_event_id = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="ID do Evento no Google")
    linha_planilha = models.IntegerField(
        blank=True, null=True, verbose_name="Linha na Planilha Google")

    status = models.CharField(
        max_length=50, choices=STATUS_CHOICES, default='confirmada')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"
        ordering = ['-inicio']
        constraints = [
            models.CheckConstraint(
                condition=Q(fim__gt=F('inicio')), name='reserva_fim_depois_inicio'),
        ]
        indexes = [
            # fim antes de inicio: o filtro "fim > X" de reservas futuras é o seletivo.
            models.Index(fields=['sala', 'fim', 'inicio'], name='reserva_sala_fim_idx'),
            # Parcial: só as linhas que o no-show ainda pode alterar (1 MB vs 18 MB).
            models.Index(
                fields=['fim'], name='reserva_noshow_idx',
                condition=Q(status='confirmada', status_checkin='Pendente')),
            models.Index(fields=['usuario', 'inicio'], name='reserva_usuario_inicio_idx'),
        ]

    def clean(self):
        if self.inicio and self.fim and self.inicio >= self.fim:
            raise ValidationError(
                "A data/hora de término deve ser posterior à data/hora de início.")

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.email} - {self.get_sala_display()} ({self.inicio.strftime('%d/%m/%Y %H:%M')})"
