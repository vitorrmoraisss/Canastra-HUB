from django.db import migrations

from core.migracoes import apagar_duplicatas, mesclar_duplicatas


def deduplicar(apps, schema_editor):
    """Remove repetições que impediriam as UniqueConstraints da 0021."""
    for rotulo, campos in [
        ('Estado', ['sigla_estado']),
        ('Cidade', ['nome_cidade', 'estado_cidade']),
        ('Competencia', ['nome_competencia', 'tipo_competencia']),
        ('Hobby', ['nome_hobby']),
    ]:
        mesclar_duplicatas(apps, apps.get_model('core', rotulo), campos)
    apagar_duplicatas(apps.get_model('core', 'UsuarioHub'), ['usuario', 'hub'])
    apagar_duplicatas(apps.get_model('core', 'NoticiaHub'), ['noticia', 'hub'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0019_alter_usuario_endereco_and_more'),
        # Empresa e Endereco apontam para Cidade/Estado
        ('empresa', '0007_empresa_criado_por_admin_id'),
    ]

    operations = [
        migrations.RunPython(deduplicar, migrations.RunPython.noop),
    ]
