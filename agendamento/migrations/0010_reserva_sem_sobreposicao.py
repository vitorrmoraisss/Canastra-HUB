"""Impede, no banco, duas reservas confirmadas da mesma sala no mesmo horário.

Só existe no PostgreSQL (ExclusionConstraint + btree_gist). No SQLite dos
testes a migration não faz nada; a checagem da view continua valendo.
"""
from django.db import migrations

NOME = 'reserva_sem_sobreposicao'
# Mesmo critério da checagem de conflito nas views.
STATUS_ATIVOS = "('confirmada')"


def criar(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    tabela = apps.get_model('agendamento', 'Reserva')._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(f'''
            SELECT a.id, b.id FROM "{tabela}" a
            JOIN "{tabela}" b ON a.id < b.id AND a.sala = b.sala
             AND tstzrange(a.inicio, a.fim) && tstzrange(b.inicio, b.fim)
            WHERE a.status IN {STATUS_ATIVOS} AND b.status IN {STATUS_ATIVOS}
        ''')
        conflitos = cursor.fetchall()
        if conflitos:
            pares = ', '.join(f'{x}x{y}' for x, y in conflitos[:20])
            raise RuntimeError(
                f'Há reservas ativas sobrepostas (ids {pares}). '
                'Cancele ou ajuste antes de migrar.'
            )
        cursor.execute('CREATE EXTENSION IF NOT EXISTS btree_gist')
        cursor.execute(f'''
            ALTER TABLE "{tabela}" ADD CONSTRAINT {NOME}
            EXCLUDE USING gist (sala WITH =, tstzrange(inicio, fim) WITH &&)
            WHERE (status IN {STATUS_ATIVOS})
        ''')


def remover(apps, schema_editor):
    if schema_editor.connection.vendor != 'postgresql':
        return
    tabela = apps.get_model('agendamento', 'Reserva')._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(f'ALTER TABLE "{tabela}" DROP CONSTRAINT IF EXISTS {NOME}')


class Migration(migrations.Migration):

    dependencies = [
        ('agendamento', '0009_configuracaoagendamento_atualizado_em_and_more'),
    ]

    operations = [
        migrations.RunPython(criar, remover),
    ]
