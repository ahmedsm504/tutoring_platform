from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        from . import admin_alerts  # noqa: F401  إشعارات الأدمن بكل حاجة بتحصل (signals)
