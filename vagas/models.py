from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, User
from django.db.models.deletion import ProtectedError
from core.models import *
from empresa.models import *
from core.auditoria import AutoriaModel, RastreavelModel

# Create your models here.

ESCOLARIDADE = (
    (0, 'Ensino Fundamental Incompleto'),
    (1, 'Ensino Fundamental Completo'),
    (2, 'Ensino Médio Incompleto'),
    (3, 'Ensino Médio Completo'),
    (4, 'Ensino Técnico'),
    (5, 'Ensino Superior Incompleto'),
    (6, 'Ensino Superior Completo'),
    (7, 'Pós-Graduação (Especialização)'),
    (8, 'Mestrado'),
    (9, 'Doutorado'),
    (10, 'Pós-Doutorado'),
)

class Vagas(AutoriaModel):
    STATUS_ATIVA = 'ativa'
    STATUS_INATIVA = 'inativa'
    STATUS_CHOICES = [
        (STATUS_ATIVA, 'Ativa'),
        (STATUS_INATIVA, 'Inativa'),
    ]

    cargo_vaga = models.CharField(max_length=100,  blank=True, null=True)
    descricao_vaga = models.TextField(blank=True, null=True)
    requisito_vaga = models.TextField(blank=True, null=True)
    
    local = models.CharField(max_length=255, blank=True, null=True)
    data_publicacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, blank=True, null=True, default=STATUS_ATIVA)

    anos_experiencia_req = models.FloatField(default=0.0,blank=True, null=True)
    nivel_formacao_req = models.PositiveSmallIntegerField(default=0, choices=ESCOLARIDADE,blank=True, null=True)

    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, related_name='vagas')
    hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, related_name='vagas', null=True, blank=True, db_index=False)

    class Meta:
        indexes = [
            models.Index(fields=['status', '-data_publicacao'], name='vaga_status_publicacao_idx'),
            models.Index(fields=['hub', 'status'], name='vaga_hub_status_idx'),
        ]

    def __str__(self):
        return f"Vaga: {self.cargo_vaga}, {self.descricao_vaga}"
    
class UsuarioVaga(RastreavelModel):
    STATUS_CANDIDATADO = 'candidatado'
    STATUS_CONTRATADO = 'contratado'
    STATUS_REJEITADO = 'rejeitado'
    STATUS_CHOICES = [
        (STATUS_CANDIDATADO, 'Candidatado'),
        (STATUS_CONTRATADO, 'Contratado'),
        (STATUS_REJEITADO, 'Rejeitado'),
    ]

    vaga = models.ForeignKey(Vagas, on_delete=models.PROTECT)
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT, db_index=False)
    data_candidatura = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_CANDIDATADO)
    data_status = models.DateTimeField(null=True, blank=True)
    ifmg_no_momento_contratacao = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'vaga'], name='unique_candidatura'),
        ]


    def __str__(self):
        return f"{self.usuario.nome_social} -> {self.vaga.cargo_vaga}"

class CursoVaga(RastreavelModel):
    vaga = models.ForeignKey(Vagas, on_delete=models.CASCADE)
    curso = models.CharField(max_length=100, blank=True, null=True)
    