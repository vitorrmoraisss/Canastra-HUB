from django.db import models
from django.db.models import F, Q

from core.auditoria import RastreavelModel
from core.models import UsuarioBase, Hub
from empresa.models import Empresa



class AtivosManager(models.Manager):
    """Manager padrão: oculta registros removidos (soft delete via isActive)."""

    def get_queryset(self):
        return super().get_queryset().filter(isActive=True)


class Evento(RastreavelModel):
    nome_evento = models.CharField(max_length=100)
    data_evento_inicio = models.DateField(blank=True, null=True)
    data_evento_fim = models.DateField(blank=True, null=True)
    horario_evento = models.TimeField(blank=True, null=True)
    local_evento = models.CharField(max_length=255, blank=True, null=True)
    publico_evento = models.CharField(max_length=255, blank=True, null=True)
    descricao_evento = models.TextField(max_length=500, blank=True, null=True)
    vagas_disponiveis = models.PositiveIntegerField(default=0)
    isActive = models.BooleanField(default=True)

    # `objects` oculta removidos; `todos` inclui os inativos (relatórios/admin).
    objects = AtivosManager()
    todos = models.Manager()
    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='eventos_criados',
    )
    hub = models.ForeignKey(
        Hub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='eventos',
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Evento'
        verbose_name_plural = 'Eventos'
        ordering = ['-data_evento_inicio']
        constraints = [
            models.CheckConstraint(
                condition=Q(data_evento_fim__isnull=True) | Q(data_evento_inicio__isnull=True)
                | Q(data_evento_fim__gte=F('data_evento_inicio')),
                name='evento_fim_depois_inicio',
            ),
        ]
        indexes = [
            models.Index(fields=['isActive', 'data_evento_inicio'], name='evento_ativo_data_idx'),
        ]

    def __str__(self):
        return f"{self.nome_evento}"

    @property
    def inscritos_count(self):
        return self.inscricoes.count()

    @property
    def vagas_restantes(self):
        if self.vagas_disponiveis == 0:
            return None  # Sem limite
        return max(0, self.vagas_disponiveis - self.inscritos_count)

    @property
    def lotado(self):
        if self.vagas_disponiveis == 0:
            return False
        return self.inscritos_count >= self.vagas_disponiveis


class InscricaoEvento(RastreavelModel):
    STATUS_PRESENCA = [
        ('pendente', 'Pendente'),
        ('presente', 'Presente'),
        ('ausente', 'Ausente'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='inscricoes',
        db_index=False,  # coberto por índice único/composto
    )
    usuario = models.ForeignKey(
        UsuarioBase,
        on_delete=models.CASCADE,
        related_name='inscricoes_eventos',
    )
    data_inscricao = models.DateTimeField(auto_now_add=True)
    presenca = models.CharField(
        max_length=10, choices=STATUS_PRESENCA, default='pendente'
    )

    class Meta:
        unique_together = ('evento', 'usuario')
        verbose_name = 'Inscrição em Evento'
        verbose_name_plural = 'Inscrições em Eventos'
        ordering = ['data_inscricao']

    def __str__(self):
        return f"{self.usuario.email} → {self.evento.nome_evento}"