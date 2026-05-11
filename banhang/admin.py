from django.contrib import admin
from django.apps import apps
from django.core.exceptions import ImproperlyConfigured

app = apps.get_app_config('banhang')
for model_name, model in app.models.items():
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass
    except ImproperlyConfigured:
        pass
