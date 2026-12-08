
"""
Django settings for canastra project.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key
from django.contrib.messages import constants as messages


# =============================================================================
# CAMINHOS E VARIÁVEIS DE AMBIENTE
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMADB_PATH = BASE_DIR / "chromadb"

# Carrega explicitamente o arquivo .env localizado na raiz do projeto.
dotenv_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=dotenv_path)


def env_bool(name, default=False):
    """Converte uma variável de ambiente em valor booleano."""
    return os.getenv(name, str(default)).strip().lower() in (
        "1", "true", "yes", "sim"
    )


# =============================================================================
# SEGURANÇA E CONFIGURAÇÕES DO DJANGO
# =============================================================================

DEBUG = env_bool("DEBUG", True)

SECRET_KEY = os.getenv("SECRET_KEY", "").strip()

if not SECRET_KEY or SECRET_KEY.startswith("<type_"):
    if DEBUG:
        # Fallback permitido somente durante o desenvolvimento local.
        SECRET_KEY = get_random_secret_key()
    else:
        raise ImproperlyConfigured(
            "SECRET_KEY deve estar definida no .env em produção."
        )

if DEBUG:
    hosts_default = "localhost,127.0.0.1"
else:
    hosts_default = ""

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", hosts_default).split(",")
    if host.strip()
]

if not DEBUG and not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "Configure ALLOWED_HOSTS com o domínio da aplicação em produção."
    )


# =============================================================================
# HTTPS E SEGURANÇA DE CONEXÃO
# =============================================================================

# Redirecionamento HTTP -> HTTPS.
# Em produção, habilitar depois de confirmar a configuração da CGTI.
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", False)

# Cookies seguros em produção e não seguros no desenvolvimento local.
SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", not DEBUG)
CSRF_COOKIE_SECURE = env_bool("CSRF_COOKIE_SECURE", not DEBUG)

# Ativar somente se houver proxy reverso configurado corretamente.
USE_X_FORWARDED_PROTO = env_bool("USE_X_FORWARDED_PROTO", False)

if USE_X_FORWARDED_PROTO:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HSTS permanece desativado até a validação completa do HTTPS.
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "0"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS", False
)
SECURE_HSTS_PRELOAD = env_bool("SECURE_HSTS_PRELOAD", False)

# Proteções adicionais.
SECURE_CONTENT_TYPE_NOSNIFF = True

# Origens confiáveis para requisições protegidas por CSRF.
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]

# Se não houver configuração explícita, utiliza a URL pública HTTPS
# como origem confiável em produção.
if not CSRF_TRUSTED_ORIGINS and not DEBUG:
    site_url_env = os.getenv("SITE_URL", "").strip().rstrip("/")
    if site_url_env.startswith("https://"):
        CSRF_TRUSTED_ORIGINS = [site_url_env]


# =============================================================================
# APLICAÇÕES
# =============================================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "empresa",
    "sistema",
    "vagas",
    "administrador",
    "treinamento",
    "perfil",
    "eventos",
    "matching",
    "agendamento",
    "marketplace",
]


# =============================================================================
# MIDDLEWARE
# =============================================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.auditoria.AuditoriaMiddleware",
    'config.middleware.NoCacheMiddleware',
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


ROOT_URLCONF = "config.urls"


# =============================================================================
# AUTENTICAÇÃO
# =============================================================================

AUTH_USER_MODEL = "core.UsuarioBase"

AUTHENTICATION_BACKENDS = [
    "core.backends.EmailBackend",
]

LOGIN_REDIRECT_URL = "core:home"
LOGOUT_REDIRECT_URL = "core:login"
LOGIN_URL = "core:login"


# =============================================================================
# TEMPLATES
# =============================================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "resources")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "administrador.context_processors.configuracao_site",
            ],
        },
    },
]


WSGI_APPLICATION = "config.wsgi.application"


# =============================================================================
# BANCO DE DADOS
# =============================================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST"),
        "PORT": os.getenv("DB_PORT"),
    }
}


# =============================================================================
# MENSAGENS
# =============================================================================

MESSAGE_TAGS = {
    messages.DEBUG: "debug",
    messages.INFO: "info",
    messages.SUCCESS: "success",
    messages.WARNING: "warning",
    messages.ERROR: "danger",
}


# =============================================================================
# VALIDAÇÃO DE SENHAS
# =============================================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# =============================================================================
# INTERNACIONALIZAÇÃO
# =============================================================================

LANGUAGE_CODE = "pt-BR"
TIME_ZONE = "America/Sao_Paulo"

USE_I18N = True
USE_TZ = True


# =============================================================================
# ARQUIVOS ESTÁTICOS
# =============================================================================

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "resources/static/"),
]


# =============================================================================
# ARQUIVOS DE MÍDIA
# =============================================================================

MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")


# =============================================================================
# CONFIGURAÇÕES GERAIS
# =============================================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

NUMBER_GRID_PAGES = 20
NUMBER_GRID_MODAL = 20


# =============================================================================
# GOOGLE APPS SCRIPT E AGENDA
# =============================================================================

APPS_SCRIPT_URL = os.getenv("APPS_SCRIPT_URL")
APPS_SCRIPT_TOKEN = os.getenv("APPS_SCRIPT_TOKEN")

ID_SALA_A = os.getenv("ID_SALA_A")
ID_SALA_B = os.getenv("ID_SALA_B")

EMAIL_HUB_APROVACAO = os.getenv(
    "EMAIL_HUB_APROVACAO",
    "hub.confirmacoes@exemplo.com"
)

HORARIO_NOTURNO_INICIO = 18
HORARIO_NOTURNO_FIM = 22

GAS_EMAIL_URL = os.getenv("GAS_EMAIL_URL")
GAS_API_SECRET = os.getenv("GAS_API_SECRET")


# =============================================================================
# URL PÚBLICA E LOGO DOS E-MAILS
# =============================================================================

SITE_URL = os.getenv(
    "SITE_URL",
    "http://localhost:8000"
).rstrip("/")

EMAIL_LOGO_URL = os.getenv(
    "EMAIL_LOGO_URL",
    "https://raw.githubusercontent.com/vitorrmoraisss/Canastra-HUB/main/resources/static/img/logoCanastra.jpeg",
)


# =============================================================================
# MATCHING
# =============================================================================

PRODUCT_MATCH_THRESHOLD = float(
    os.getenv("PRODUCT_MATCH_THRESHOLD", 55.0)
)


# =============================================================================
# E-MAIL SEMANAL DE VAGAS COMPATÍVEIS
# =============================================================================

VAGAS_EMAIL_DIA_SEMANA = int(
    os.getenv("VAGAS_EMAIL_DIA_SEMANA", 0)
)

VAGAS_EMAIL_HORARIO = os.getenv(
    "VAGAS_EMAIL_HORARIO", "09:00"
).strip()

try:
    VAGAS_EMAIL_HORA, VAGAS_EMAIL_MINUTO = (
        int(parte) for parte in VAGAS_EMAIL_HORARIO.split(":")
    )

    if not (
        0 <= VAGAS_EMAIL_DIA_SEMANA <= 6
        and 0 <= VAGAS_EMAIL_HORA <= 23
        and 0 <= VAGAS_EMAIL_MINUTO <= 59
    ):
        raise ValueError

except ValueError:
    raise ImproperlyConfigured(
        "Configure VAGAS_EMAIL_DIA_SEMANA (0 a 6) e "
        "VAGAS_EMAIL_HORARIO (HH:MM) corretamente no .env."
    )


VAGAS_EMAIL_SCORE_MINIMO = float(
    os.getenv("VAGAS_EMAIL_SCORE_MINIMO", 0.5)
)

VAGAS_EMAIL_LIMITE = int(
    os.getenv("VAGAS_EMAIL_LIMITE", 5)
)

VAGAS_EMAIL_TENTATIVAS = int(
    os.getenv("VAGAS_EMAIL_TENTATIVAS", 3)
)


# =============================================================================
# RECUPERAÇÃO DE SENHA
# =============================================================================

RECUPERACAO_URL = os.getenv("RECUPERACAO_URL")
RECUPERACAO_API_KEY = os.getenv("RECUPERACAO_API_KEY")


# =============================================================================
# SESSÕES
# =============================================================================

# HC-290: expiração de sessão após 15 minutos de inatividade.
SESSION_COOKIE_AGE = 900
SESSION_SAVE_EVERY_REQUEST = True
