from django.apps import AppConfig

class IpTrackingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ip_tracking'
    
    def ready(self):
        # Import signals or tasks
        import ip_tracking.signals