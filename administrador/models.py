from django.db import models

# Create your models here.
class ConfiguracaoSite(models.Model):
    """Informações institucionais editáveis pelo administrador.

    Existe uma única linha (pk=1). Use sempre ConfiguracaoSite.obter().
    """

    email_contato = models.EmailField(
        'E-mail de contato', max_length=254, blank=True,
        default='canastrahub.bambui@ifmg.edu.br',
    )
    telefone = models.CharField(
        max_length=30, blank=True, default='(37) 3431-4901',
    )
    endereco = models.CharField(
        max_length=255, blank=True,
        default='IFMG Campus Bambuí, Bambuí – MG',
    )
    link_mapa = models.URLField(
        'Link do mapa', max_length=500, blank=True,
        default=(
            'https://www.google.com/maps/place/IFMG+Campus+Bambu%C3%AD/'
            '@-20.0357893,-46.0127586,1428m/data=!3m1!1e3!4m6!3m5!1s0x94b3e93b6265b15b:'
            '0x5c7e8f490ffc60b6!8m2!3d-20.0331216!4d-46.0095271!16s%2Fg%2F1ttdp250'
        ),
    )
    descricao_rodape = models.TextField(
        'Descrição do rodapé', blank=True,
        default=(
            'Hub de inovação e empreendedorismo do IFMG Campus Bambuí. '
            'Conecta produtores, empresas, estudantes e especialistas da '
            'região da Serra da Canastra.'
        ),
    )

    class Meta:
        verbose_name = 'Configuração do site'
        verbose_name_plural = 'Configurações do site'

    def save(self, *args, **kwargs):
        self.pk = 1  # garante uma única linha
        super().save(*args, **kwargs)

    @classmethod
    def obter(cls):
        config, _ = cls.objects.get_or_create(pk=1)
        return config

    @property
    def telefone_href(self):
        """Telefone no formato do link tel: (ex.: +553734314901)."""
        digitos = ''.join(c for c in self.telefone if c.isdigit())
        if not digitos:
            return ''
        if len(digitos) in (10, 11):
            digitos = '55' + digitos
        return '+' + digitos

    def __str__(self):
        return 'Configurações do site'