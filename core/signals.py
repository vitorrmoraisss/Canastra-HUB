from django.db.models.signals import post_delete
from django.dispatch import receiver

from core.models import Usuario


@receiver(post_delete, sender=Usuario, dispatch_uid="core.apagar_registros_dependentes_usuario")
def apagar_registros_dependentes_usuario(sender, instance, **kwargs):
    """Remove endereço, objetivo, formação e redes do usuário apagado.

    O FK desses registros fica em Usuario, então o CASCADE do banco não os
    alcança e eles ficariam órfãos.
    """
    for campo in Usuario.REGISTROS_DEPENDENTES:
        relacionado_id = getattr(instance, f"{campo}_id")
        if relacionado_id:
            Usuario._meta.get_field(campo).related_model.objects.filter(
                pk=relacionado_id
            ).delete()


# ──────────────────────────────────────────
# Auditoria: histórico de alterações
# ──────────────────────────────────────────

from django.apps import apps
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_save, pre_save

from core.auditoria import usuario_atual

# Modelos cujo histórico completo é gravado em RegistroAuditoria.
MODELOS_AUDITADOS = (
    'agendamento.Reserva',
    'agendamento.ConfiguracaoAgendamento',
    'administrador.ConfiguracaoSite',
    'empresa.Empresa',
    'vagas.Vagas',
    'vagas.UsuarioVaga',
    'core.UsuarioBase',
    'core.Hub',
)

# Campos de controle que mudam em todo save e só gerariam ruído.
CAMPOS_IGNORADOS = {'atualizado_em', 'atualizado_por', 'data_atualizacao', 'password', 'last_login'}


def _valor(instancia, campo):
    valor = campo.value_from_object(instancia)
    if hasattr(valor, 'name') and not isinstance(valor, str):  # FieldFile
        return valor.name or None
    if isinstance(valor, (list, set, tuple)):
        return [str(v) for v in valor]
    return valor


def _estado(instancia):
    return {
        campo.attname: _valor(instancia, campo)
        for campo in instancia._meta.concrete_fields
        if campo.attname not in CAMPOS_IGNORADOS and campo.name not in CAMPOS_IGNORADOS
    }


def _registrar(instancia, acao, alteracoes):
    from core.models import RegistroAuditoria

    usuario = usuario_atual()
    RegistroAuditoria.objects.create(
        content_type=ContentType.objects.get_for_model(instancia, for_concrete_model=False),
        object_id=str(instancia.pk),
        representacao=str(instancia)[:255],
        acao=acao,
        alteracoes=alteracoes,
        usuario=usuario if usuario is not None and usuario.pk else None,
    )


def _antes_de_salvar(sender, instance, raw=False, **kwargs):
    if raw:
        return
    instance._auditoria_antes = None
    if instance.pk is not None:
        anterior = sender._base_manager.filter(pk=instance.pk).first()
        if anterior is not None:
            instance._auditoria_antes = _estado(anterior)


def _depois_de_salvar(sender, instance, created, raw=False, **kwargs):
    from core.models import RegistroAuditoria

    if raw:
        return
    depois = _estado(instance)
    antes = getattr(instance, '_auditoria_antes', None)
    if created or antes is None:
        _registrar(instance, RegistroAuditoria.ACAO_CRIACAO, depois)
        return
    diferencas = {
        campo: [antes.get(campo), valor]
        for campo, valor in depois.items()
        if antes.get(campo) != valor
    }
    if diferencas:
        _registrar(instance, RegistroAuditoria.ACAO_ALTERACAO, diferencas)


def _depois_de_excluir(sender, instance, **kwargs):
    from core.models import RegistroAuditoria

    _registrar(instance, RegistroAuditoria.ACAO_EXCLUSAO, _estado(instance))


def conectar_auditoria():
    for rotulo in MODELOS_AUDITADOS:
        modelo = apps.get_model(rotulo)
        uid = f'auditoria.{rotulo}'
        pre_save.connect(_antes_de_salvar, sender=modelo, dispatch_uid=f'{uid}.pre_save')
        post_save.connect(_depois_de_salvar, sender=modelo, dispatch_uid=f'{uid}.post_save')
        post_delete.connect(_depois_de_excluir, sender=modelo, dispatch_uid=f'{uid}.post_delete')
