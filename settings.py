# Add to INSTALLED_APPS
INSTALLED_APPS = [
    # ...
    'ip_tracking',
    'django_ratelimit',
    'django_celery_beat',
    # ...
]

# Middleware
MIDDLEWARE = [
    # ...
    'ip_tracking.middleware.IPLoggingMiddleware',
    # ...
]

# Rate limiting configuration (Task 3)
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'
RATELIMIT_KEY_PREFIX = 'ratelimit'

# Cache configuration (for Redis)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Celery configuration (Task 4)
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'

# IP Geolocation settings (Task 2)
IPGEOLOCATION_SETTINGS = {
    'provider': 'ipinfo.io',
    'api_key': '',  # Add your API key here
    'cache_timeout': 86400,  # 24 hours
}

# Privacy settings
IP_ANONYMIZATION = True
LOG_RETENTION_DAYS = 30

# Rate limit settings
RATELIMIT_DEFAULTS = {
    'authenticated': '10/m',
    'anonymous': '5/m',
}