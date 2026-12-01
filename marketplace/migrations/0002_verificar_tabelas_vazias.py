from django.db import migrations


def verificar(apps, schema_editor):
    """Impede apagar as tabelas do marketplace se houver dados nelas."""
    for nome in ('OfertaProduto', 'DemandaProduto'):
        total = apps.get_model('marketplace', nome).objects.count()
        if total:
            raise RuntimeError(
                f'marketplace.{nome} tem {total} registro(s). Migre os dados para '
                'empresa.Produto / core.InteresseCompra antes de remover a tabela.'
            )


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(verificar, migrations.RunPython.noop),
    ]
