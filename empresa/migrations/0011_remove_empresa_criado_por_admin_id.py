from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('empresa', '0010_copiar_criado_por_admin'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='empresa',
            name='criado_por_admin_id',
        ),
    ]
