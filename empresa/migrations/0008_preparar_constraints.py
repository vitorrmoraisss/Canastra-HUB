from django.db import migrations
from django.db.models import Count

from core.migracoes import apagar_duplicatas


def preparar(apps, schema_editor):
    Empresa = apps.get_model('empresa', 'Empresa')
    EmpresaHub = apps.get_model('empresa', 'EmpresaHub')

    # hub passa a ser obrigatório e o par (empresa, hub) único
    EmpresaHub.objects.filter(hub__isnull=True).delete()
    apagar_duplicatas(EmpresaHub, ['empresa', 'hub'])

    # CNPJ repetido não tem correção automática segura: exige revisão manual.
    repetidos = list(
        Empresa.objects.exclude(cnpj='')
        .values('cnpj').annotate(qtd=Count('pk')).filter(qtd__gt=1)
        .values_list('cnpj', flat=True)
    )
    if repetidos:
        raise RuntimeError(
            'Há empresas com CNPJ repetido; corrija antes de migrar: '
            + ', '.join(repetidos)
        )


class Migration(migrations.Migration):

    dependencies = [
        ('empresa', '0007_empresa_criado_por_admin_id'),
        ('core', '0020_deduplicar_antes_das_constraints'),
    ]

    operations = [
        migrations.RunPython(preparar, migrations.RunPython.noop),
    ]
