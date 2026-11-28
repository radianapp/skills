# Celery: Setup

## 2. Setup

```bash
uv add celery redis django-celery-beat django-celery-results flower
```

```python
# config/celery.py
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
```

```python
# config/__init__.py
from .celery import app as celery_app
__all__ = ("celery_app",)
```

```python
# settings/base.py
INSTALLED_APPS = [
    ...
    "django_celery_beat",
    "django_celery_results",
]

CELERY_BROKER_URL = env("REDIS_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = "django-db"  # via django-celery-results, atau "redis://..."
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Jakarta"
CELERY_ENABLE_UTC = True

# Safety defaults — WAJIB di semua project
CELERY_TASK_ACKS_LATE = True              # ack setelah task selesai, bukan saat diterima
CELERY_TASK_REJECT_ON_WORKER_LOST = True  # requeue jika worker mati di tengah jalan
CELERY_WORKER_PREFETCH_MULTIPLIER = 1     # cegah satu worker "borong" banyak task
CELERY_TASK_TIME_LIMIT = 300              # hard limit 5 menit (sesuaikan per kasus)
CELERY_TASK_SOFT_TIME_LIMIT = 270         # soft limit, raise exception sebelum hard kill
```

---

## 3. Task Routing & Queue Separation

### Definisikan Queue Berdasarkan Karakteristik, Bukan Sekadar Nama

Pisahkan queue berdasarkan kebutuhan resource dan prioritas — task ringan jangan diblok oleh task berat, dan task time-sensitive harus diproses lebih dulu.

```python
# settings/base.py
from kombu import Queue, Exchange

CELERY_TASK_QUEUES = (
    Queue("default", Exchange("default"), routing_key="default"),
    Queue("high_priority", Exchange("high"), routing_key="high"),
    Queue("crawling", Exchange("crawling"), routing_key="crawling"),     # contoh: crawler
    Queue("notifications", Exchange("notif"), routing_key="notif"),
    Queue("reports", Exchange("reports"), routing_key="reports"),        # export PDF/Excel
    Queue("webhooks", Exchange("webhooks"), routing_key="webhooks"),     # contoh: webhook pembayaran
)

CELERY_TASK_DEFAULT_QUEUE = "default"
CELERY_TASK_DEFAULT_EXCHANGE_TYPE = "direct"
CELERY_TASK_DEFAULT_ROUTING_KEY = "default"
```

### Routing — Konfigurasi, Bukan Hardcode di Kode

Hardcoding nama queue di dalam kode tidak disarankan; praktik terbaik adalah menggunakan configuration router (`task_routes`).

```python
# settings/base.py
CELERY_TASK_ROUTES = {
    "apps.taliti.tasks.*": {"queue": "crawling"},
    "apps.notifications.tasks.send_*": {"queue": "notifications"},
    "apps.reports.tasks.generate_*": {"queue": "reports"},
    "apps.payments.tasks.process_webhook": {"queue": "webhooks"},
    "apps.core.tasks.urgent_*": {"queue": "high_priority"},
}
```

### Worker per Queue — Pisahkan Resource

```bash
# Worker untuk task ringan/cepat — concurrency tinggi
uv run celery -A config worker -Q default,high_priority -c 8 -n worker-fast@%h

# Worker untuk crawling — concurrency rendah, resource lebih besar per task
uv run celery -A config worker -Q crawling -c 2 -n worker-crawl@%h

# Worker untuk reports — isolasi karena bisa pakai banyak memory (PDF/Excel generation)
uv run celery -A config worker -Q reports -c 2 -n worker-reports@%h

# Worker untuk webhook payment — prioritas tinggi, harus responsif
uv run celery -A config worker -Q webhooks -c 4 -n worker-webhook@%h
```

> **Kenapa dipisah:** task crawling yang berat tidak boleh membuat antrian notifikasi macet. Worker reports yang memory-intensive tidak boleh berbagi resource dengan webhook payment yang harus low-latency.

### Priority Queue (Native Redis Priority)

```python
# settings/base.py — priority level via Redis (best-effort, bukan garansi keras)
CELERY_BROKER_TRANSPORT_OPTIONS = {
    "priority_steps": list(range(10)),
    "sep": ":",
    "queue_order_strategy": "priority",
}
```

```python
# tasks.py — kirim dengan priority (0 = tertinggi, 9 = terendah)
process_payment_webhook.apply_async(args=[payload], priority=0)
send_marketing_email.apply_async(args=[user_id], priority=8)
```

> Catatan penting: priority berbasis Redis tidak akan seketat priority di level broker server (seperti RabbitMQ), dan sifatnya pendekatan (approximate) — tapi untuk kebutuhan umum biasanya sudah cukup baik. Untuk garansi keras, gunakan **queue terpisah** + **worker terpisah**, bukan hanya priority flag.

---

## 4. Retry Strategy

### Exponential Backoff — Pola Standar

```python
# tasks.py
from celery import shared_task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

@shared_task(
    bind=True,
    max_retries=5,
    autoretry_for=(ConnectionError, TimeoutError),  # hanya retry error transient
    retry_backoff=True,        # exponential: 1s, 2s, 4s, 8s, 16s...
    retry_backoff_max=600,     # cap maksimal 10 menit
    retry_jitter=True,         # tambah random jitter, cegah thundering herd
)
def fetch_external_api(self, url: str):
    response = httpx.get(url, timeout=10)
    response.raise_for_status()
    return response.json()
```

### Retry Manual — Kontrol Lebih Detail

```python
@shared_task(bind=True, max_retries=5)
def process_payment_webhook(self, payload: dict):
    try:
        PaymentService.process(payload)
    except PaymentGatewayTimeout as exc:
        # Transient error → retry dengan exponential backoff manual
        countdown = 2 ** self.request.retries
        logger.warning(f"Retry #{self.request.retries}, tunggu {countdown}s")
        raise self.retry(exc=exc, countdown=countdown)
    except PaymentValidationError:
        # Logic error → JANGAN retry, langsung gagal dan log
        logger.error(f"Payload invalid, tidak di-retry: {payload}")
        raise  # tidak ada self.retry() → task gagal permanen
```

### Bedakan Error Transient vs Logic Error

```python
# ✅ WAJIB dipisah — jangan retry semua exception secara membabi buta

# Transient (retry masuk akal): network timeout, rate limit, service down sementara
TRANSIENT_ERRORS = (ConnectionError, TimeoutError, httpx.HTTPStatusError)

# Logic error (JANGAN retry — akan gagal lagi dengan cara yang sama):
# - ValidationError, ObjectDoesNotExist, data malformed, permission denied

@shared_task(bind=True, max_retries=3, autoretry_for=TRANSIENT_ERRORS, retry_backoff=True)
def sync_external_data(self, record_id: str):
    record = Record.objects.get(pk=record_id)  # DoesNotExist → tidak akan auto-retry, benar
    response = call_external_api(record)        # ConnectionError → auto-retry, benar
    record.sync_status = "completed"
    record.save()
```

> Gunakan queue retry terpisah untuk task yang gagal, agar tidak menyumbat queue utama. Pisahkan juga retry policy berdasarkan jenis kegagalan — kegagalan terkait network bisa dirutekan ke queue dengan interval retry lebih panjang, sementara logic error langsung fail-fast untuk mencegah infinite loop.

---

## 5. Idempotency — Wajib untuk Semua Task

Task harus aman dijalankan berulang kali dengan hasil yang sama (karena retry, duplicate trigger, atau worker crash di tengah eksekusi).

```python
# ❌ TIDAK idempotent — jika di-retry, saldo bertambah dua kali
@shared_task
def add_balance(user_id, amount):
    user = User.objects.get(pk=user_id)
    user.balance += amount
    user.save()

# ✅ Idempotent — gunakan idempotency key, cek dulu sebelum proses
@shared_task(bind=True, max_retries=3)
def add_balance(self, user_id, amount, idempotency_key):
    if Transaction.objects.filter(idempotency_key=idempotency_key).exists():
        logger.info(f"Transaction {idempotency_key} sudah diproses, skip.")
        return

    with transaction.atomic():
        Transaction.objects.create(
            user_id=user_id, amount=amount, idempotency_key=idempotency_key
        )
        User.objects.filter(pk=user_id).update(balance=F("balance") + amount)
```

```python
# ✅ Idempotent dengan get_or_create — untuk operasi create
@shared_task
def send_welcome_email(user_id):
    user = User.objects.get(pk=user_id)
    sent, created = EmailLog.objects.get_or_create(
        user=user, email_type="welcome",
        defaults={"sent_at": timezone.now()},
    )
    if not created:
        return  # sudah pernah dikirim, skip
    EmailService.send_welcome(user)
```

---

