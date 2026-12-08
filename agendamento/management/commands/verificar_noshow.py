import logging
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from agendamento.utils import processar_noshow_banco
from core.management.commands.limpar_tokens_expirados import limpar_tokens_expirados

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Atualiza o status de reservas expiradas sem check-in para "nao_compareceu"'

    def add_arguments(self, parser):
        parser.add_argument(
            '--loop', type=int, metavar='SEGUNDOS', default=0,
            help='Executa continuamente, repetindo a cada N segundos.')

    def handle(self, *args, **options):
        intervalo = options['loop']
        if not intervalo:
            self._executar()
            return
        while True:
            close_old_connections()
            try:
                self._executar()
                # Aproveita o mesmo processo periódico para a limpeza do 2FA.
                limpar_tokens_expirados()
            except Exception:
                logger.exception('Erro ao processar no-show de reservas')
            finally:
                close_old_connections()
            time.sleep(intervalo)

    def _executar(self):
        total = processar_noshow_banco()
        if total > 0:
            self.stdout.write(self.style.SUCCESS(
                f'Sucesso: {total} reserva(s) atualizada(s) para "nao_compareceu".'))
        else:
            self.stdout.write(self.style.NOTICE(
                'Nenhuma reserva pendente para atualização.'))
