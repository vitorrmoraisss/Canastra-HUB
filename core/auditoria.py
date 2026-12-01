"""Rastreabilidade: usuário da requisição atual e modelos base com autoria.

O middleware guarda o usuário autenticado num ContextVar; os modelos que
herdam de AutoriaModel/RastreavelModel preenchem criado_por/atualizado_por
no save() a partir dele. Fora de uma requisição (comandos, testes) o
usuário é None e os campos ficam como estão.
"""
from contextlib import contextmanager
from contextvars import ContextVar

from django.conf import settings
from django.db import models
from django.utils import timezone

_usuario_atual = ContextVar('usuario_atual', default=None)


def usuario_atual():
    return _usuario_atual.get()


@contextmanager
def como_usuario(usuario):
    """Define o autor das alterações fora de uma requisição (comandos, testes)."""
    token = _usuario_atual.set(usuario)
    try:
        yield
    finally:
        _usuario_atual.reset(token)


class AuditoriaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = getattr(request, 'user', None)
        if usuario is None or not usuario.is_authenticated:
            usuario = None
        token = _usuario_atual.set(usuario)
        try:
            return self.get_response(request)
        finally:
            _usuario_atual.reset(token)


class AutoriaModel(models.Model):
    """Quem criou e quem alterou o registro por último."""

    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, editable=False, related_name='+',
        verbose_name='Criado por',
    )
    atualizado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, editable=False, related_name='+',
        verbose_name='Atualizado por',
    )

    class Meta:
        abstract = True

    def _preencher_rastreio(self, update_fields):
        campos = []
        usuario = usuario_atual()
        if usuario is not None:
            if self._state.adding and self.criado_por_id is None:
                self.criado_por = usuario
            self.atualizado_por = usuario
            campos.append('atualizado_por')
        return campos

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        campos = self._preencher_rastreio(update_fields)
        if update_fields is not None and campos:
            kwargs['update_fields'] = set(update_fields) | set(campos)
        super().save(*args, **kwargs)


class RastreavelModel(AutoriaModel):
    """Autoria + datas de criação e última alteração."""

    # default=timezone.now (e não auto_now_add) para permitir adicionar as
    # colunas em tabelas que já têm registros.
    criado_em = models.DateTimeField('Criado em', default=timezone.now, editable=False)
    atualizado_em = models.DateTimeField('Atualizado em', default=timezone.now, editable=False)

    class Meta:
        abstract = True

    def _preencher_rastreio(self, update_fields):
        campos = super()._preencher_rastreio(update_fields)
        self.atualizado_em = timezone.now()
        campos.append('atualizado_em')
        return campos
