import os
from pathlib import Path
from dotenv import load_dotenv
import dj_database_url
from django.core.exceptions import ImproperlyConfigured

# =========================
# BASE DIR & ENV
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


DEBUG = env_bool("DEBUG", True)
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-local-development-only"
    else:
        raise ImproperlyConfigured("Defina SECRET_KEY no ambiente de produção.")

default_hosts = "localhost,127.0.0.1" if DEBUG else "localhost,127.0.0.1,.onrender.com"
ALLOWED_HOSTS = [host.strip() for host in os.getenv("ALLOWED_HOSTS", default_hosts).split(",") if host.strip()]


# =========================
# APLICAÇÕES
# =========================
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "api",
]

# =========================
# MIDDLEWARE
# =========================
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # <--- necessário para produção
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =========================
# DATABASE: local SQLite or Supabase PostgreSQL via DATABASE_URL
# =========================
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
DB_POOLER_MODE = os.getenv("DB_POOLER_MODE", "direct").strip().lower()
if DB_POOLER_MODE not in {"direct", "session", "transaction"}:
    raise ImproperlyConfigured(
        "DB_POOLER_MODE deve ser direct, session ou transaction."
    )

if DATABASE_URL:
    try:
        database_config = dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=int(os.getenv("DB_CONN_MAX_AGE", "60")),
            conn_health_checks=True,
            ssl_require=env_bool("DB_SSL_REQUIRE", True),
        )
    except (TypeError, ValueError) as exc:
        raise ImproperlyConfigured("DATABASE_URL ou DB_CONN_MAX_AGE inválido.") from exc

    if DB_POOLER_MODE == "transaction":
        # Transaction poolers can route each transaction to a different server connection.
        database_config["DISABLE_SERVER_SIDE_CURSORS"] = True

    DATABASES = {"default": database_config}
elif DEBUG:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured(
        "Defina DATABASE_URL para PostgreSQL/Supabase ou ative DEBUG apenas em desenvolvimento."
    )


# =========================
# REST FRAMEWORK
# =========================
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
}

"""
CSRF_TRUSTED_ORIGINS = ["https://*.onrender.com"]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
"""
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
}
# =========================
# CORS
# =========================
DEFAULT_CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://acma-admin.vercel.app",
    "https://www.acmaconsultancy.com",
    "https://acmaconsultancy.com",
]
CORS_ALLOWED_ORIGINS = list(dict.fromkeys(
    DEFAULT_CORS_ALLOWED_ORIGINS
    + [
        origin.strip().rstrip("/")
        for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ]
))
CORS_ALLOW_ALL_ORIGINS = DEBUG

CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]

# =========================
# LINGUAGEM & TIMEZONE
# =========================
LANGUAGE_CODE = "pt-pt"
TIME_ZONE = "Africa/Maputo"
USE_I18N = True
USE_TZ = True

# =========================
# STATIC & MEDIA
# =========================
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT", BASE_DIR / "media"))

# O backend S3 compatível do Supabase é activado automaticamente quando as
# credenciais estão completas. O nome antigo SUPABASE_S3_* continua aceite para
# não quebrar ambientes que já o tenham configurado.
storage_env = {
    "AWS_ACCESS_KEY_ID": os.getenv("AWS_ACCESS_KEY_ID", "").strip()
    or os.getenv("SUPABASE_S3_ACCESS_KEY_ID", "").strip(),
    "AWS_SECRET_ACCESS_KEY": os.getenv("AWS_SECRET_ACCESS_KEY", "").strip()
    or os.getenv("SUPABASE_S3_SECRET_ACCESS_KEY", "").strip(),
    "AWS_STORAGE_BUCKET_NAME": os.getenv("AWS_STORAGE_BUCKET_NAME", "").strip()
    or os.getenv("SUPABASE_STORAGE_BUCKET", "").strip()
    or "documentos",
    "AWS_S3_ENDPOINT_URL": os.getenv("AWS_S3_ENDPOINT_URL", "").strip()
    or os.getenv("SUPABASE_S3_ENDPOINT_URL", "").strip(),
    "AWS_S3_REGION_NAME": os.getenv("AWS_S3_REGION_NAME", "").strip()
    or os.getenv("SUPABASE_S3_REGION", "").strip(),
}
storage_credentials_configured = all(
    storage_env[name]
    for name in (
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_S3_ENDPOINT_URL",
        "AWS_S3_REGION_NAME",
    )
)
storage_toggle = os.getenv("USE_SUPABASE_STORAGE")
USE_SUPABASE_STORAGE = (
    env_bool("USE_SUPABASE_STORAGE")
    if storage_toggle is not None
    else storage_credentials_configured
)

# O disco local do Render é efémero; recusar iniciar sem storage persistente
# evita que novos uploads pareçam bem-sucedidos e desapareçam num deploy.
if env_bool("RENDER") and not USE_SUPABASE_STORAGE:
    raise ImproperlyConfigured(
        "No Render, configure o Supabase Storage com USE_SUPABASE_STORAGE=True "
        "e as variáveis AWS_* antes de iniciar o serviço."
    )

if USE_SUPABASE_STORAGE and not storage_credentials_configured:
    missing_storage_settings = [
        name
        for name in (
            "AWS_ACCESS_KEY_ID",
            "AWS_SECRET_ACCESS_KEY",
            "AWS_S3_ENDPOINT_URL",
            "AWS_S3_REGION_NAME",
        )
        if not storage_env[name]
    ]
    raise ImproperlyConfigured(
        "Supabase Storage activo, mas faltam: " + ", ".join(missing_storage_settings)
    )

default_storage = (
    {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "access_key": storage_env["AWS_ACCESS_KEY_ID"],
            "secret_key": storage_env["AWS_SECRET_ACCESS_KEY"],
            "bucket_name": storage_env["AWS_STORAGE_BUCKET_NAME"],
            "endpoint_url": storage_env["AWS_S3_ENDPOINT_URL"],
            "region_name": storage_env["AWS_S3_REGION_NAME"],
            "addressing_style": "path",
            "signature_version": "s3v4",
            "default_acl": None,
            "querystring_auth": True,
            "querystring_expire": 300,
            "file_overwrite": False,
        },
    }
    if USE_SUPABASE_STORAGE
    else {"BACKEND": "django.core.files.storage.FileSystemStorage"}
)

STORAGES = {
    "default": default_storage,
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# =========================
# DJANGO DEFAULTS
# =========================
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

ROOT_URLCONF = "backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "backend.wsgi.application"
