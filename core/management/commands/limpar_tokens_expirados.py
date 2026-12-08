from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import CodigoVerificacao, DispositivoConfiavel

# Códigos usados/expirados ficam um dia para consulta antes de sair.
MARGEM = timedelta(days=1)


def limpar_tokens_expirados():
    limite = timezone.now() - MARGEM
    codigos, _ = CodigoVerificacao.objects.filter(expira_em__lt=limite).delete()
    dispositivos, _ = DispositivoConfiavel.objects.filter(expira_em__lt=limite).delete()
    return codigos, dispositivos


class Command(BaseCommand):
    help = 'Apaga códigos 2FA e dispositivos confiáveis expirados há mais de 1 dia.'

    def handle(self, *args, **options):
        codigos, dispositivos = limpar_tokens_expirados()
        self.stdout.write(
            f'{codigos} código(s) e {dispositivos} dispositivo(s) expirado(s) removido(s).')
