from django.db import migrations

from core.migracoes import apagar_duplicatas


def preparar(apps, schema_editor):
    UsuarioVaga = apps.get_model('vagas', 'UsuarioVaga')
    # Candidatura repetida: mantém a primeira (menor id).
    apagar_duplicatas(UsuarioVaga, ['usuario', 'vaga'])


class Migration(migrations.Migration):

    dependencies = [
        ('vagas', '0006_alter_usuariovaga_usuario_alter_usuariovaga_vaga_and_more'),
    ]

    operations = [
        migrations.RunPython(preparar, migrations.RunPython.noop),
    ]
