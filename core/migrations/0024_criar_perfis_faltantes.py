from django.db import migrations


def criar_perfis(apps, schema_editor):
    """Toda conta tipo 'usuario' passa a ter perfil Usuario (vazio, se faltava)."""
    UsuarioBase = apps.get_model('core', 'UsuarioBase')
    Usuario = apps.get_model('core', 'Usuario')
    sem_perfil = UsuarioBase.objects.filter(tipo='usuario').exclude(
        pk__in=Usuario.objects.values('user_id'))
    Usuario.objects.bulk_create([Usuario(user=conta) for conta in sem_perfil])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0023_perfil_minimo_usuario'),
    ]

    operations = [
        migrations.RunPython(criar_perfis, migrations.RunPython.noop),
    ]
