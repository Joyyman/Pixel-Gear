# pixel_gear/wsgi.py
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pixel_gear.settings")
application = get_wsgi_application()