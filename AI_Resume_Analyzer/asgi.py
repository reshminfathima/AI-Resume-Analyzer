"""ASGI config for AI_Resume_Analyzer project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI_Resume_Analyzer.settings')

application = get_asgi_application()
