from django.db import models
from django.db.models import F, Q

from core.auditoria import RastreavelModel
from core.models import UsuarioBase, Hub
from empresa.models import Empresa


class AtivosManager(models.Manager):
    """Manager padrão: oculta registros removidos (soft delete via isActive)."""

    def get_queryset(self):
        return super().get_queryset().filter(isActive=True)


class Treinamento(RastreavelModel):
    nome = models.CharField(max_length=100)
    data_inicio = models.DateField(blank=True, null=True)
    data_fim = models.DateField(blank=True, null=True)
    local = models.CharField(max_length=255, blank=True, null=True)
    publico_alvo = models.CharField(max_length=255, blank=True, null=True)
    descricao = models.TextField(max_length=250, blank=True, null=True)
    vagas_disponiveis = models.PositiveIntegerField(default=0)       # novo
    empresa = models.ForeignKey(
    Empresa,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='treinamentos_criados',
    )
    isActive = models.BooleanField(default=True)

    # `objects` oculta removidos; `todos` inclui os inativos (relatórios/admin).
    objects = AtivosManager()
    todos = models.Manager()
    tipo_setc = models.CharField(max_length=100, blank=True, null=True)  # apagar
    hub = models.ForeignKey(                                          # novo
        Hub, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='treinamentos'
    )
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(data_fim__isnull=True) | Q(data_inicio__isnull=True)
                | Q(data_fim__gte=F('data_inicio')),
                name='treinamento_fim_depois_inicio',
            ),
        ]
        indexes = [
            models.Index(fields=['isActive', 'data_inicio'], name='treinamento_ativo_data_idx'),
        ]

    def __str__(self):
        return self.nome


class SessaoTreinamento(RastreavelModel):         # novo — múltiplos horários
    treinamento = models.ForeignKey(
        Treinamento, on_delete=models.CASCADE, related_name='sessoes'
    )
    data = models.DateField()
    horario = models.TimeField()

    def __str__(self):
        return f"{self.treinamento.nome} — {self.data} {self.horario}"


class InscricaoTreinamento(RastreavelModel):
    STATUS_PRESENCA = [
        ('pendente', 'Pendente'),
        ('presente', 'Presente'),
        ('ausente', 'Ausente'),
    ]

    treinamento = models.ForeignKey(Treinamento, on_delete=models.CASCADE, related_name='inscricoes', db_index=False)
    usuario = models.ForeignKey(UsuarioBase, on_delete=models.CASCADE)
    data_inscricao = models.DateTimeField(auto_now_add=True)
    presenca = models.CharField(max_length=10, choices=STATUS_PRESENCA, default='pendente')

    class Meta:
        unique_together = ('treinamento', 'usuario')

    def __str__(self):
        return f"{self.usuario.email} → {self.treinamento.nome}"
    
class ListaEspera(RastreavelModel):
    treinamento = models.ForeignKey(Treinamento, on_delete=models.CASCADE, related_name='lista_espera', db_index=False)
    usuario = models.ForeignKey(UsuarioBase, on_delete=models.CASCADE)
    data_entrada = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('treinamento', 'usuario')
        ordering = ['data_entrada']

    def __str__(self):
        return f"{self.usuario.email} → Lista de Espera: {self.treinamento.nome}"