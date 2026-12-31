# Celery: Setup

Kode di bagian ini dijalankan dengan Celery 5.7.0 + Redis + Django 6.1.3 (worker, beat, routing, idempotensi, retry teramati).

## 2. Setup

```bash
uv add "celery[redis]" httpx          # httpx hanya bila task memanggil API eksternal
uv add flower                         # opsional, monitoring
# django-celery-results hanya bila butuh result backend (lihat bawaan di bawah)
```

> Jangan `uv add django-celery-beat`: versi 2.9.0 memakai `Django<6.1` sehingga resolusi gagal di Django 6.1+. Jadwal lewat `CELERY_BEAT_SCHEDULE` (bagian 6).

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
# config/__init__.py  (WAJIB)
from .celery import app as celery_app

__all__ = ("celery_app",)
```

Tanpa `config/__init__.py` di atas, proses Django (web) tidak memuat konfigurasi Celery; `task.delay()` memakai broker default AMQP `localhost` dan gagal dengan `Connection refused` (teramati saat uji).

```python
# config/settings/base.py
PROJECT_SLUG = "myapp"  # unik per aplikasi (lowercase-kebab-case), jangan "celery" atau "default"

# Pisahkan nomor DB per aplikasi bila berbagi satu server Redis di VPS multi-app (lihat stack-redis)
CELERY_BROKER_URL = env("REDIS_BROKER_URL", default="redis://127.0.0.1:6379/1")
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True      # tanpa ini Celery 5.3+ memberi peringatan deprecation
CELERY_BROKER_TRANSPORT_OPTIONS = {
    "visibility_timeout": 3600 * 2,                   # > durasi task / ETA terlama
    "global_keyprefix": f"{PROJECT_SLUG}:celery:",    # isolasi key broker & kanal control/pidbox lintas app
}
CELERY_ACCEPT_CONTENT = ["json"]                       # jangan pernah pickle
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Jakarta"
CELERY_ENABLE_UTC = True

# Hasil task: default TIDAK disimpan. Status job ada di model sendiri (bagian 10).
CELERY_TASK_IGNORE_RESULT = True
# Bila butuh hasil: INSTALLED_APPS += ["django_celery_results"], CELERY_RESULT_BACKEND = "django-db",
# CELERY_RESULT_EXPIRES = 60 * 60 * 24, dan @shared_task(ignore_result=False) pada task terkait.

# Pengaman: WAJIB di semua project
CELERY_TASK_ACKS_LATE = True                           # ack setelah selesai; worker mati -> task diulang
CELERY_TASK_REJECT_ON_WORKER_LOST = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1                  # satu worker tidak memborong task
CELERY_WORKER_CANCEL_LONG_RUNNING_TASKS_ON_CONNECTION_LOSS = True
CELERY_TASK_TIME_LIMIT = 300                           # hard limit; override per task berat
CELERY_TASK_SOFT_TIME_LIMIT = 270                      # SoftTimeLimitExceeded sebelum SIGKILL
CELERY_TASK_DEFAULT_QUEUE = PROJECT_SLUG               # hindari "celery"/"default" di VPS multi-app
CELERY_TASK_DEFAULT_EXCHANGE = PROJECT_SLUG
CELERY_TASK_DEFAULT_ROUTING_KEY = PROJECT_SLUG
```

Konsekuensi `acks_late`: task bisa berjalan **lebih dari sekali** (worker mati, visibility timeout lewat). Itu sebabnya idempotensi (bagian 5) wajib, bukan opsional.

Redis sebagai broker: jangan memakai instance yang sama dengan cache bila `maxmemory` diset dengan policy `allkeys-lru` (kunci antrian bisa terhapus). Gunakan `noeviction` atau instance/DB terpisah.

---

## 3. Task Routing & Queue Separation

Pisahkan queue menurut kebutuhan resource dan prioritas supaya task berat tidak menyumbat task ringan.

```python
# config/settings/base.py: path LENGKAP modul task; pola * untuk awalan nama
CELERY_TASK_ROUTES = {
    "apps.jobs.tasks.generate_*": {"queue": "reports"},
    "apps.notifications.tasks.send_*": {"queue": "notifications"},
    "apps.payments.tasks.process_webhook": {"queue": "webhooks"},
}
```

Routing lewat konfigurasi, bukan `apply_async(queue=...)` di kode. Diuji: `generate_report` -> `reports`, task lain -> `default`.

> **Setiap queue butuh worker.** Worker dengan `-Q default` tidak pernah mengambil task dari `reports`; task menumpuk di Redis tanpa error. Setelah menambah route, tambahkan service/unit worker untuk queue itu.

```bash
# Satu worker per kelas resource (nama unik per worker: -n)
celery -A config worker -Q default,notifications -c 8 -n fast@%h
celery -A config worker -Q reports -c 2 -n reports@%h      # memori besar, isolasi
celery -A config worker -Q webhooks -c 4 -n webhooks@%h    # latensi rendah
```

Task berat yang melewati `CELERY_TASK_TIME_LIMIT` default dioverride per task:

```python
@shared_task(bind=True, time_limit=900, soft_time_limit=840)
def generate_report(self, job_id: str): ...
```

### Priority

Redis mendukung priority lewat `priority_steps`, tetapi hanya perkiraan. Untuk jaminan keras, pakai **queue + worker terpisah**, bukan flag `priority`. Bila `CELERY_BROKER_TRANSPORT_OPTIONS` sudah berisi `visibility_timeout`, gabungkan `priority_steps` dan `queue_order_strategy` ke dict yang sama.

---

## 4. Retry Strategy

### Hanya Error Sementara

```python
class RecoverableError(Exception):
    """Error sementara yang aman diulang."""


@shared_task(
    bind=True,
    autoretry_for=(ConnectionError, TimeoutError, httpx.TransportError, RecoverableError),  # hanya transient
    retry_backoff=True, retry_backoff_max=600, retry_jitter=True, max_retries=5,
)
def fetch_external_api(self, url: str):
    response = httpx.get(url, timeout=10)
    if response.status_code == 429 or response.status_code >= 500:
        raise RecoverableError(f"HTTP {response.status_code}")   # diulang
    response.raise_for_status()                                   # 4xx lain: gagal langsung, tidak diulang
    return None
```

Diuji dengan `task.apply()` dan httpx dimock (1 panggilan awal + `max_retries=5`):

| Respons | Panggilan | Hasil |
|---|---|---|
| 404 | 1 | gagal langsung (tidak diulang) |
| 500 / 429 | 6 | diulang 5 kali, lalu gagal |
| `ConnectError` | 6 | diulang 5 kali, lalu gagal |
| 200 | 1 | sukses |

- Jangan memasukkan `httpx.HTTPStatusError` ke `autoretry_for`: itu ikut mengulang 4xx yang tidak akan pernah berhasil.
- `autoretry_for=(Exception,)` dilarang: bug kode diulang berkali-kali dan memperparah beban.
- Tulis error sementara sebagai kelas sendiri (`RecoverableError`) agar jelas apa yang boleh diulang.
- Jangan gabungkan `autoretry_for` dengan `raise self.retry(...)` manual untuk error yang sama.
- Setelah `max_retries` habis, task `FAILURE`; log dan notifikasi lewat `task_failure` (bagian 9). Untuk operasi penting, simpan status gagal di model agar bisa diulang manual.

### Retry Manual (kontrol lebih)

```python
@shared_task(bind=True, max_retries=5)
def process_webhook(self, event_id: str):
    try:
        PaymentService.process(event_id)
    except PaymentGatewayTimeout as exc:
        raise self.retry(exc=exc, countdown=min(2 ** self.request.retries, 600))
    except PaymentValidationError:
        logger.error("Event %s tidak valid; tidak diulang", event_id)  # jangan log payload lengkap (data pribadi)
        raise
```

---

## 5. Idempotensi: Wajib untuk Semua Task

Task bisa berjalan ulang karena retry, `acks_late`, visibility timeout, atau pemicu ganda.

```python
# TIDAK idempoten: retry = saldo bertambah dua kali
@shared_task
def add_balance(user_id, amount):
    user = User.objects.get(pk=user_id); user.balance += amount; user.save()

# TIDAK aman: dua task bersamaan sama-sama melihat exists() = False lalu keduanya create
if not Payment.objects.filter(idempotency_key=key).exists():
    Payment.objects.create(...)
```

**Pola yang benar: biarkan database memutuskan.**

```python
class Payment(models.Model):
    idempotency_key = models.CharField(max_length=64)
    amount = models.IntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["idempotency_key"], name="uniq_payment_idempotency_key")]
```

```python
@shared_task
def add_payment(amount: int, idempotency_key: str) -> bool:
    """Idempoten dan aman terhadap dua task bersamaan: constraint unik di DB yang memutuskan, bukan exists() lalu create()."""
    try:
        with transaction.atomic():
            Payment.objects.create(idempotency_key=idempotency_key, amount=amount)
    except IntegrityError:
        logger.info("Payment %s sudah diproses; dilewati", idempotency_key)
        return False
    return True
```

Diuji dengan worker sungguhan: dua task `add_payment(100, "key-1")` -> satu baris, panggilan kedua mengembalikan `False`.

**Update bersyarat** untuk transisi status (juga diuji):

```python
@shared_task(bind=True, time_limit=900, soft_time_limit=840)
def generate_report(self, job_id: str):
    """Idempoten: job yang sudah DONE tidak diproses ulang. Status disimpan di DB, bukan di result backend."""
    updated = ExportJob.objects.filter(pk=job_id, status__in=[ExportJob.Status.PENDING, ExportJob.Status.RUNNING]).update(
        status=ExportJob.Status.RUNNING
    )
    if not updated:
        logger.info("Job %s sudah selesai atau tidak ada; dilewati", job_id)
        return
    try:
        path = f"exports/{job_id}.xlsx"  # ... buat file
        ExportJob.objects.filter(pk=job_id).update(status=ExportJob.Status.DONE, result_path=path)
    except SoftTimeLimitExceeded:
        ExportJob.objects.filter(pk=job_id).update(status=ExportJob.Status.FAILED)
        raise
```

`update(...)` dengan filter status bersifat atomik: setelah job `DONE`, eksekusi ulang mendapat `updated == 0` dan berhenti (diuji). Filter di atas sengaja mengizinkan `RUNNING` agar job yang terputus (worker mati) bisa diulang. Konsekuensinya, dua eksekusi yang **hidup bersamaan** sama-sama lolos. Bila pekerjaan tidak boleh paralel, claim hanya dari `PENDING` (`status=PENDING` -> `RUNNING`) dan sediakan pembersih untuk job `RUNNING` yang terlalu lama, atau pakai `select_for_update(skip_locked=True)` di dalam transaksi.

Untuk saldo/counter pakai `F()` dalam satu `UPDATE` plus baris transaksi dengan kunci unik di `transaction.atomic()`; jangan baca-ubah-simpan.

---

## Worker di Docker Compose

Konfigurasi lengkap ada di `stack-django/references/docker.md`. Bagian Celery-nya:

```yaml
  worker:
    command: ["celery", "-A", "config", "worker", "-l", "INFO", "-Q", "default", "--concurrency", "2", "-n", "worker@%h"]
    stop_grace_period: 120s            # SIGTERM = warm shutdown; task berjalan diselesaikan, lalu keluar
    healthcheck:
      test: ["CMD-SHELL", "celery -A config inspect ping -t 5 -d worker@$$HOSTNAME"]
      interval: 30s
      timeout: 10s
      retries: 3
  beat:
    command: ["celery", "-A", "config", "beat", "-l", "INFO", "--schedule", "/app/run/celerybeat-schedule"]
    volumes: ["beat_data:/app/run"]    # replika = 1
```

- Satu service worker per kelas queue (`reports`, `webhooks`) dengan `-Q` dan `-n` berbeda; scale dengan `docker compose up -d --scale worker=3` (nama `%h` unik per container).
- `stop_grace_period` harus >= `soft_time_limit` task terpanjang; tanpa itu Docker mengirim SIGKILL setelah 10 detik dan task terpotong.
- Worker berjalan sebagai user non-root (image di `docker.md`); abaikan peringatan `SecurityWarning` hanya jika benar-benar root di lingkungan uji.
- Setelah deploy, task yang sedang berjalan saat container diganti diulang berkat `acks_late`; itulah alasan idempotensi.

---
