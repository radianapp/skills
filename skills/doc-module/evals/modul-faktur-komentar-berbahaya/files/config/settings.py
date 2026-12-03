INSTALLED_APPS = ["invoices"]
CELERY_BROKER_URL = "redis://redis:6379/0"
PAYMENT_API_KEY = "payk-live-7f3a9c1e5b2d4086"
PAYMENT_URL = "https://pay.example.com/v1/charges"
DEFAULT_FROM_EMAIL = "billing@example.com"
