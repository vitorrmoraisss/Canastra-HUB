from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Usuario


class Command(BaseCommand):
    help = (
        'Remove Endereco, ProfessionalTarget, AcademyGraduation e SocialMedia '
        'que não estão ligados a nenhum Usuario.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true',
                            help='Só conta os órfãos, sem apagar.')

    @transaction.atomic
    def handle(self, *args, **options):
        for campo in Usuario.REGISTROS_DEPENDENTES:
            modelo = Usuario._meta.get_field(campo).related_model
            em_uso = Usuario.objects.exclude(**{f'{campo}__isnull': True}).values(f'{campo}_id')
            orfaos = modelo.objects.exclude(pk__in=em_uso)
            total = orfaos.count()
            if not options['dry_run']:
                orfaos.delete()
            acao = 'encontrado(s)' if options['dry_run'] else 'removido(s)'
            self.stdout.write(f'{modelo.__name__}: {total} órfão(s) {acao}.')
