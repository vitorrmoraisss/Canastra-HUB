from django.db import migrations


def copiar(apps, schema_editor):
    """Converte o inteiro criado_por_admin_id na FK criado_por."""
    Empresa = apps.get_model('empresa', 'Empresa')
    UsuarioBase = apps.get_model('core', 'UsuarioBase')
    ids_validos = set(UsuarioBase.objects.values_list('pk', flat=True))
    for empresa in Empresa.objects.filter(criado_por_admin_id__gt=0, criado_por__isnull=True):
        if empresa.criado_por_admin_id in ids_validos:
            empresa.criado_por_id = empresa.criado_por_admin_id
            empresa.save(update_fields=['criado_por'])


def reverter(apps, schema_editor):
    Empresa = apps.get_model('empresa', 'Empresa')
    for empresa in Empresa.objects.filter(criado_por__is_admin=True):
        empresa.criado_por_admin_id = empresa.criado_por_id
        empresa.save(update_fields=['criado_por_admin_id'])


class Migration(migrations.Migration):

    dependencies = [
        ('empresa', '0009_empresa_rastreio_e_constraints'),
    ]

    operations = [
        migrations.RunPython(copiar, reverter),
    ]
