import os

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from django.core.serializers.json import DjangoJSONEncoder
from django.contrib.contenttypes.models import ContentType

from core.auditoria import AutoriaModel, RastreavelModel

LANGUAGE_FLUENCY = [
    ('Básico', 'Básico'),
    ('Intermediário', 'Intermediário'),
    ('Avançado', 'Avançado'),
    ('Fluente', 'Fluente'),
    ('Nativo', 'Nativo')
]

LANGUAGE_CHOICES = [
    ('Inglês', 'Inglês'),
    ('Espanhol', 'Espanhol'),
    ('Francês', 'Francês'),
    ('Alemão', 'Alemão'),
    ('Mandarim', 'Mandarim'),
    ('Japonês', 'Japonês'),
    ('Italiano', 'Italiano'),
    ('Russo', 'Russo'),
    ('Árabe', 'Árabe'),
    ('Português', 'Português'),
    ('Outro', 'Outro')
]

class UsuarioManager(BaseUserManager):
    def create_user(self, email, nome, tipo, password=None):
        if not email:
            raise ValueError('O usuário deve ter um endereço de e-mail')
        user = self.model(email=self.normalize_email(
            email), nome=nome, tipo=tipo)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nome, tipo, password=None):
        user = self.create_user(email, nome, tipo, password)
        user.is_admin = True
        user.save(using=self._db)
        return user


class UsuarioBase(AbstractBaseUser):
    nome = models.CharField(max_length=300)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)

    tipo = models.CharField(max_length=10, null=False)

    foto = models.ImageField(upload_to="fotos_perfil/",
                             validators=[FileExtensionValidator(
                                 allowed_extensions=["jpg", "png", "jpeg"])],
                             null=True,
                             blank=True,
                             default=None)
    objects = UsuarioManager()
    USERNAME_FIELD = 'email'

    REQUIRED_FIELDS = ['nome']

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin


class Estado(models.Model):
    nome_estado = models.CharField(max_length=100)
    sigla_estado = models.CharField(max_length=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['sigla_estado'], name='unique_sigla_estado'),
        ]

    def __str__(self):
        return f"{self.nome_estado} ({self.sigla_estado})"


class Cidade(models.Model):
    nome_cidade = models.CharField(max_length=100)
    estado_cidade = models.ForeignKey(Estado, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['nome_cidade', 'estado_cidade'], name='unique_cidade_por_estado'),
        ]

    def __str__(self):
        return f"{self.nome_cidade} - {self.estado_cidade.sigla_estado}"


# Endereço
class Endereco(RastreavelModel):
    cep = models.CharField(max_length=10)
    rua = models.CharField(max_length=255)
    bairro = models.CharField(max_length=255)
    numero = models.CharField(max_length=10)
    complemento = models.CharField(max_length=255, blank=True, null=True)
    cidade = models.ForeignKey(Cidade, on_delete=models.PROTECT)
    estado = models.ForeignKey(Estado, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.rua}, {self.numero} - {self.bairro}, {self.cidade.nome_cidade} - {self.estado.sigla_estado}"

# Usuário do Sistema
class Usuario(AutoriaModel):
    # Os registros abaixo pertencem ao usuário, mas o FK está em Usuario.
    # SET_NULL evita que apagar um Endereco apague o Usuario; a remoção dos
    # registros dependentes quando o Usuario é apagado fica em core/signals.py.
    REGISTROS_DEPENDENTES = (
        'endereco', 'objetivo_profissional', 'formacao_academica', 'social_media'
    )

    user = models.OneToOneField(
        UsuarioBase,
        on_delete=models.CASCADE,
        primary_key=True
    )

    # informação pessoal
    nome_social = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    # Obrigatórios no cadastro (blank=False), mas o banco aceita vazio para o
    # perfil mínimo criado por core.perfis.garantir_perfil.
    data_nascimento = models.DateField(null=True)

    genero = models.CharField(
        max_length=255, default=''
    )

    estado_civil = models.CharField(
        max_length=255, default=''
    )

    nacionalidade = models.CharField(
        max_length=255, default=''
    )

    telefone = models.CharField(
        max_length=20, default=''
    )

    # vínculo com IFMG
    ifmg = models.BooleanField(
        default=False
    )

    # endereço
    endereco = models.OneToOneField(
        Endereco,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    # objetivo profissional
    objetivo_profissional = models.OneToOneField(
        'ProfessionalTarget',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    # formação acadêmica
    formacao_academica = models.OneToOneField(
        'AcademyGraduation',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='formacao_academica'
    )

    # redes sociais e links
    social_media = models.OneToOneField(
        'SocialMedia',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    # competências
    competencias = models.ManyToManyField(
        'Competencia',
        blank=True
    )

    # informações adicionais
    interesses_hobbies = models.ManyToManyField(
        'Hobby',
        blank=True
    )

    # metadados
    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    atualizado_em = models.DateTimeField(
        auto_now=True
    )

    # -------------------------
    # Propriedades do endereço
    # -------------------------

    @property
    def cep(self):
        return self.endereco.cep if self.endereco else None

    @property
    def rua(self):
        return self.endereco.rua if self.endereco else None

    @property
    def bairro(self):
        return self.endereco.bairro if self.endereco else None

    @property
    def numero(self):
        return self.endereco.numero if self.endereco else None

    @property
    def complemento(self):
        return self.endereco.complemento if self.endereco else None

    @property
    def cidade(self):
        return (
            self.endereco.cidade
            if self.endereco and self.endereco.cidade
            else None
        )

    @property
    def estado(self):
        return (
            self.endereco.estado
            if self.endereco and self.endereco.estado
            else None
        )

    # -------------------------
    # Propriedades profissionais
    # -------------------------

    @property
    def cargo_pretendido(self):
        return (
            self.objetivo_profissional.cargo_pretendido
            if self.objetivo_profissional
            else None
        )

    @property
    def area_interesse(self):
        return (
            self.objetivo_profissional.area_interesse
            if self.objetivo_profissional
            else None
        )

    @property
    def pretensao_salarial(self):
        return (
            self.objetivo_profissional.pretensao_salarial
            if self.objetivo_profissional
            else None
        )

    @property
    def disponibilidade(self):
        return (
            self.objetivo_profissional.disponibilidade
            if self.objetivo_profissional
            else None
        )

    @property
    def remoto(self):
        return (
            self.objetivo_profissional.remoto
            if self.objetivo_profissional
            else None
        )

    # -------------------------
    # Propriedades redes sociais
    # -------------------------

    @property
    def linkedin(self):
        return (
            self.social_media.linkedin
            if self.social_media
            else None
        )

    @property
    def github(self):
        return (
            self.social_media.github
            if self.social_media
            else None
        )

    @property
    def instagram(self):
        return (
            self.social_media.instagram
            if self.social_media
            else None
        )

    @property
    def facebook(self):
        return (
            self.social_media.facebook
            if self.social_media
            else None
        )

    @property
    def site_pessoal(self):
        return (
            self.social_media.site_pessoal
            if self.social_media
            else None
        )

    # -------------------------
    # Propriedades acessibilidade
    # -------------------------

    @property
    def _acessibilidade(self):
        # Relação OneToOne reversa: lança exceção quando não existe registro
        try:
            return self.acessibilidade
        except Acessibilidade.DoesNotExist:
            return None

    @property
    def pessoa_com_deficiencia(self):
        acessibilidade = self._acessibilidade
        return acessibilidade.pessoa_com_deficiencia if acessibilidade else False

    @property
    def tipo_deficiencia(self):
        acessibilidade = self._acessibilidade
        return acessibilidade.tipo_deficiencia if acessibilidade else None

    @property
    def necessidade_adaptacao(self):
        acessibilidade = self._acessibilidade
        return acessibilidade.necessidade_adaptacao if acessibilidade else None

    def __str__(self):
        return self.nome_social or self.user.email

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'


class ProfessionalTarget(RastreavelModel):
    cargo_pretendido = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    area_interesse = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    pretensao_salarial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    disponibilidade = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    remoto = models.BooleanField(
        default=False
    )


class AcademyGraduation(RastreavelModel):
    instituicao_nome = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    grau_escolaridade = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    curso_graduacao = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    situacao_academica = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    data_acad_inicio = models.DateField(
        blank=True,
        null=True
    )

    data_acad_fim = models.DateField(
        blank=True,
        null=True
    )


class SocialMedia(RastreavelModel):
    linkedin = models.URLField(
        blank=True,
        null=True
    )

    github = models.URLField(
        blank=True,
        null=True
    )

    instagram = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    facebook = models.URLField(
        blank=True,
        null=True
    )

    site_pessoal = models.URLField(
        blank=True,
        null=True
    )


class Competencia(RastreavelModel):
    nome_competencia = models.CharField(
        max_length=255
    )

    tipo_competencia = models.CharField(
        max_length=50,
        choices=[
            ('tecnica', 'Técnica'),
            ('comportamental', 'Comportamental')
        ]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['nome_competencia', 'tipo_competencia'], name='unique_competencia'),
        ]

    def __str__(self):
        return f"{self.nome_competencia} ({self.tipo_competencia})"


class Hobby(RastreavelModel):
    nome_hobby = models.CharField(
        max_length=255
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['nome_hobby'], name='unique_nome_hobby'),
        ]

    def __str__(self):
        return self.nome_hobby


class Acessibilidade(RastreavelModel):
    usuario = models.OneToOneField(
        'Usuario',
        on_delete=models.CASCADE,
        related_name='acessibilidade'
    )

    pessoa_com_deficiencia = models.BooleanField(
        default=False
    )

    tipo_deficiencia = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    necessidade_adaptacao = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        nome = getattr(
            self.usuario,
            'nome_social',
            None
        )

        if not nome:
            nome = getattr(
                getattr(
                    self.usuario,
                    'user',
                    None
                ),
                'email',
                None
            ) or 'usuário'

        return f"Acessibilidade de {nome}"


class Attachment(RastreavelModel):
    usuario = models.ForeignKey(
        'Usuario',
        on_delete=models.CASCADE,
        related_name='attachments'
    )

    file = models.FileField(
        upload_to='attachments/'
    )

    description = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    def __str__(self):
        nome = getattr(
            self.usuario,
            'nome_social',
            None
        )

        if not nome:
            nome = getattr(
                getattr(
                    self.usuario,
                    'user',
                    None
                ),
                'email',
                None
            ) or 'usuário'

        return (
            f"Attachment for {nome}: "
            f"{self.description or 'No description'}"
        )

class LimitedModel(RastreavelModel):

    def __init__(self, *args, max_instances=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_instances = max_instances if max_instances is not None else int(os.getenv("DEFAULT_INSTANCES", 3))

    class Meta:
        abstract = True

    def clean(self):
        if self.usuario_id:
            model_class = self.__class__
            qtd = model_class.objects.filter(usuario=self.usuario).exclude(pk=self.pk).count()
            if qtd >= self.max_instances:
                raise ValidationError(f'Usuário pode ter no máximo {self.max_instances} {model_class.__name__.lower()}s.')

class ExperienciaProfissional(LimitedModel):

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='experiencias')
    nome_empresa = models.CharField(max_length=255, blank=True, null=True)
    cargo = models.CharField(max_length=255, blank=True, null=True)
    data_inicio = models.DateField(blank=True, null=True)
    data_fim = models.DateField(blank=True, null=True)  
    
    def __init__(self, *args, **kwargs):
        super().__init__(max_instances=int(os.getenv("EXPERIENCIA_PROFISSIONAL_INSTANCES",3)), *args, **kwargs)

    def __str__(self):
        return f"{self.cargo} - {self.nome_empresa}"


class CursoExtraCurricular(LimitedModel):
    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='cursos_extras')
    nome_curso = models.CharField(max_length=255, blank=True, null=True)
    instituicao = models.CharField(max_length=255, blank=True, null=True)
    carga_horaria = models.PositiveIntegerField(blank=True, null=True)
    data_conclusao = models.DateField(blank=True, null=True)
    link_certificado = models.URLField(blank=True, null=True)

    def __init__(self, *args, **kwargs):
        super().__init__(max_instances=int(os.getenv("CURSO_EXTRA_CURRICULAR_INSTANCES",3)), *args, **kwargs)

    def __str__(self):
        return "\n".join([
            self.nome_curso
        ])


class Idioma(LimitedModel):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='idiomas', db_index=False)
    language = models.CharField(max_length=100, choices=LANGUAGE_CHOICES)
    fluency = models.CharField(max_length=100, choices=LANGUAGE_FLUENCY, blank=True, null=True)

    def __init__(self, *args, **kwargs):
        super().__init__(max_instances=int(os.getenv("IDIOMA_INSTANCES",3)), *args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'language'], name='unique_idioma_por_usuario')
        ]

    def __str__(self):
        return f"{self.language} ({self.fluency})"


class Hub(RastreavelModel):
    nome_hub = models.CharField(max_length=100, unique=True)
    descricao_hub = models.CharField(max_length=250)
    foto_hub = models.ImageField(upload_to="fotos_hub/",
                             validators=[FileExtensionValidator(
                                 allowed_extensions=["jpg", "png", "jpeg"])],
                             null=True,
                             blank=True,
                             default=None)
    isActive = models.BooleanField(default=True)
    area_foco_hub = models.TextField(blank=True, default="")
    tecnologias_hub = models.TextField(blank=True, default="")

    def __str__(self):
        return f"{self.nome_hub}"


class UsuarioHub(RastreavelModel):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_index=False)
    hub = models.ForeignKey(Hub, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'hub'], name='unique_usuario_hub'),
        ]

    def __str__(self):
        return f"{self.usuario.nome_social or self.usuario.user.nome} - {self.hub.nome_hub}"


class Sala(RastreavelModel):
    hubs = models.ManyToManyField(Hub, related_name='salas', blank=True)
    nome_sala = models.CharField(max_length=100)
    descricao_recursos = models.TextField()
    foto_sala = models.ImageField(upload_to="fotos_sala/",
                             validators=[FileExtensionValidator(
                                 allowed_extensions=["jpg", "png", "jpeg"])],
                             null=True,
                             blank=True,
                             default=None)
    isActive = models.BooleanField(default=True)

    def __str__(self):
        nomes_hubs = ", ".join(self.hubs.values_list('nome_hub', flat=True))
        if nomes_hubs:
            return f"{self.nome_sala} ({nomes_hubs})"
        return self.nome_sala


class SalaImagem(RastreavelModel):
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE, related_name='imagens')
    imagem = models.ImageField(upload_to="fotos_sala/",
                             validators=[FileExtensionValidator(
                                 allowed_extensions=["jpg", "png", "jpeg"])])
    ordem = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"Imagem {self.ordem} de {self.sala.nome_sala}"


class Noticia(RastreavelModel):
    titulo_noticia = models.CharField(max_length=250)
    descricao_noticia = models.CharField(max_length=250)
    fonte = models.CharField(max_length=50)
    url = models.URLField(blank=True, null=True)
    isActive = models.BooleanField(default=True)
    isHome = models.BooleanField(default=True)
    imagem_noticia = models.ImageField(upload_to="fotos_noticia/",
                             validators=[FileExtensionValidator(
                                 allowed_extensions=["jpg", "png", "jpeg"])],
                             null=True,
                             blank=True,
                             default=None)

class NoticiaHub(RastreavelModel):
    noticia = models.ForeignKey(Noticia, on_delete=models.CASCADE, db_index=False)
    hub = models.ForeignKey(Hub, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['noticia', 'hub'], name='unique_noticia_hub'),
        ]


class MensagemContato(models.Model):
    # Limite de mensagem e resposta: mantém o e-mail (HTML escapado) abaixo do limite do provedor.
    LIMITE_TEXTO = 5000

    TIPO_CHOICES = [
        ('duvida', 'Dúvida'),
        ('sugestao', 'Sugestão'),
        ('elogio', 'Elogio'),
        ('reclamacao', 'Reclamação'),
    ]

    nome = models.CharField(max_length=255)
    email = models.EmailField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    mensagem = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)

    resposta = models.TextField(blank=True, null=True)
    respondido_em = models.DateTimeField(blank=True, null=True)
    respondido_por = models.ForeignKey(
        UsuarioBase,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='mensagens_contato_respondidas',
    )

    def __str__(self):
        return f"{self.nome} ({self.get_tipo_display()})"

    @property
    def respondida(self):
        return self.respondido_em is not None


class InteresseCompra(AutoriaModel):
    """Interesse de compra declarado por um usuário (demanda).

    Categoria/descrição usadas como critério de compatibilidade com Produto —
    sujeitas à definição final do cliente para o processo de Match.
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='interesses_compra')
    categoria_interesse = models.CharField(max_length=150, blank=True, default="")
    descricao_interesse = models.TextField(blank=True, default="")
    preco_maximo = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    isActive = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.usuario_id}: {self.categoria_interesse or self.descricao_interesse}"



class CodigoVerificacao(models.Model):
    """Código de 6 dígitos enviado por e-mail no login (2FA). Guarda só o hash."""
    usuario = models.ForeignKey(UsuarioBase, on_delete=models.CASCADE, related_name='codigos_verificacao', db_index=False)
    codigo_hash = models.CharField(max_length=128)
    criado_em = models.DateTimeField(auto_now_add=True)
    expira_em = models.DateTimeField()
    tentativas = models.PositiveSmallIntegerField(default=0)
    usado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['usuario', 'expira_em'], name='codigo_usuario_expira_idx'),
            models.Index(fields=['expira_em'], name='codigo_expira_idx'),
        ]

    def __str__(self):
        return f"Código de {self.usuario} ({self.criado_em:%d/%m/%Y %H:%M})"


class DispositivoConfiavel(models.Model):
    """Navegador dispensado do 2FA por 30 dias. Guarda só o SHA-256 do token do cookie."""
    usuario = models.ForeignKey(UsuarioBase, on_delete=models.CASCADE, related_name='dispositivos_confiaveis')
    token_hash = models.CharField(max_length=64, unique=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    expira_em = models.DateTimeField()
    ultimo_uso = models.DateTimeField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['expira_em'], name='dispositivo_expira_idx'),
        ]

    def __str__(self):
        return f"Dispositivo de {self.usuario}"


class RegistroAuditoria(models.Model):
    """Histórico de criação, alteração e exclusão dos modelos auditados.

    Preenchido pelos sinais em core/signals.py. `alteracoes` guarda
    {campo: [valor_antigo, valor_novo]}; na exclusão, o último estado.
    """
    ACAO_CRIACAO = 'criacao'
    ACAO_ALTERACAO = 'alteracao'
    ACAO_EXCLUSAO = 'exclusao'
    ACAO_CHOICES = [
        (ACAO_CRIACAO, 'Criação'),
        (ACAO_ALTERACAO, 'Alteração'),
        (ACAO_EXCLUSAO, 'Exclusão'),
    ]

    content_type = models.ForeignKey(ContentType, on_delete=models.PROTECT, db_index=False)
    object_id = models.CharField(max_length=64)
    representacao = models.CharField(max_length=255, blank=True)
    acao = models.CharField(max_length=10, choices=ACAO_CHOICES)
    alteracoes = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    usuario = models.ForeignKey(
        UsuarioBase, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='registros_auditoria',
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Registro de auditoria'
        verbose_name_plural = 'Registros de auditoria'
        ordering = ['-criado_em']
        indexes = [
            models.Index(fields=['content_type', 'object_id'], name='auditoria_objeto_idx'),
            models.Index(fields=['criado_em'], name='auditoria_criado_em_idx'),
        ]

    def __str__(self):
        return f"{self.get_acao_display()} {self.content_type.model}#{self.object_id}"
