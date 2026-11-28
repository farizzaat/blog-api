import os

from celery import Celery

from .conf import BLOG_ENV_ID

settings_module = "settings.base" if BLOG_ENV_ID == "local" else f"settings.{BLOG_ENV_ID}"
os.environ.setdefault("DJANGO_SETTINGS_MODULE", settings_module)

app = Celery("blog_api")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()