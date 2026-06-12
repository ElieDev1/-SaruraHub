"""ASGI config for SaruraHub project."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sarurahub.settings")
application = get_asgi_application()
