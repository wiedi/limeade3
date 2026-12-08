"""
Django settings for limeade3 project.

For more information on this file, see
https://docs.djangoproject.com/en/1.6/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/1.6/ref/settings/
"""

import os
from pathlib import Path

from rest_framework.pagination import PageNumberPagination

BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/1.6/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "j$$kmmp9=jt=6es4$@l2$j653b)5hk_p!%#tei_z$7y4px&)1z"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = (
	"django.contrib.admin",
	"django.contrib.auth",
	"django.contrib.contenttypes",
	"django.contrib.sessions",
	"django.contrib.messages",
	"django.contrib.staticfiles",
	"rest_framework",
	"mail",
)

MIDDLEWARE = (
	"django.contrib.sessions.middleware.SessionMiddleware",
	"django.middleware.common.CommonMiddleware",
	"django.middleware.csrf.CsrfViewMiddleware",
	"django.contrib.auth.middleware.AuthenticationMiddleware",
	"django.contrib.messages.middleware.MessageMiddleware",
	"django.middleware.clickjacking.XFrameOptionsMiddleware",
)

ROOT_URLCONF = "limeade3.urls"

WSGI_APPLICATION = "limeade3.wsgi.application"

TEMPLATES = [
	{
		"BACKEND": "django.template.backends.django.DjangoTemplates",
		"APP_DIRS": True,
		"OPTIONS": {
			"context_processors": [
				"django.template.context_processors.debug",
				"django.template.context_processors.request",
				"django.template.context_processors.static",
				"django.template.context_processors.media",
				"django.contrib.auth.context_processors.auth",
				"django.contrib.messages.context_processors.messages",
			],
		},
	},
]

# Database
# https://docs.djangoproject.com/en/1.6/ref/settings/#databases

DATABASES = {
	"default": {
		"ENGINE": "django.db.backends.sqlite3",
		"NAME": BASE_DIR / "db/db.sqlite3",
		"OPTIONS": {
			"transaction_mode": "IMMEDIATE",
			"timeout": 20,
			"init_command": """
				PRAGMA journal_mode=WAL;
				PRAGMA synchronous=NORMAL;
				PRAGMA cache_size=-16000;
				PRAGMA temp_store=MEMORY;
			""",
		},
	}
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")
REDIS_URL_TEST = os.environ.get("REDIS_URL", "redis://redis:6379/2")

# Internationalization
# https://docs.djangoproject.com/en/1.6/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_L10N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.6/howto/static-files/

STATIC_URL = "/static/"


class StandardPagination(PageNumberPagination):
	page_size = 10
	page_size_query_param = "page_size"


REST_FRAMEWORK = {
	"DEFAULT_PAGINATION_CLASS": "limeade3.settings.StandardPagination",
	"DEFAULT_AUTHENTICATION_CLASSES": [],
}


STATIC_ROOT = BASE_DIR / "static/"

# Infra

IMPORT_DNS_TOKEN_PREFIX = os.environ.get("IMPORT_DNS_TOKEN_PREFIX", "_core-mail-token")
