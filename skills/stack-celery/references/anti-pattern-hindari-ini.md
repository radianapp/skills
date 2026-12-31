# Celery: Anti-Pattern, Hindari Ini

## 11. Anti-Pattern

```python
# SALAH: tanpa idempotensi; retry atau pengiriman ganda = charge dua kali
@shared_task
def charge_customer(amount):
    stripe.charge(amount)

# SALAH: exists() lalu create(); dua task bersamaan sama-sama lolos
if not Payment.objects.filter(idempotency_key=key).exists():
    Payment.objects.create(idempotency_key=key, ...)
# BENAR: UniqueConstraint + create() dalam atomic, tangkap IntegrityError

# SALAH: retry semua exception (bug kode ikut diulang)
@shared_task(bind=True, max_retries=10, autoretry_for=(Exception,))

# SALAH: HTTPStatusError di autoretry_for (4xx permanen ikut diulang)
autoretry_for=(httpx.HTTPStatusError,)

# SALAH: retry instan tanpa backoff
raise self.retry(exc=exc, countdown=0)

# SALAH: task dikirim sebelum transaksi commit; worker tidak menemukan barisnya
with transaction.atomic():
    job = Job.objects.create(...)
    process_job.delay(job.pk)            # race
# BENAR: transaction.on_commit(lambda: process_job.delay(str(job.pk)))

# SALAH: objek model atau UUID sebagai argumen (tidak JSON-serializable / data basi)
process_job.delay(job)                   # kirim str(job.pk)

# SALAH: queue di-route ke nama yang tidak punya worker
CELERY_TASK_ROUTES = {"apps.reports.tasks.*": {"queue": "reports"}}   # tanpa worker -Q reports: task menumpuk diam-diam

# SALAH: beberapa aplikasi di satu VPS berbagi Redis DB /0 + queue bawaan "celery" + nodename "celery@%H"
# Akibat: worker app lain mencuri task lalu membuangnya sebagai "Received unregistered task" dan muncul DuplicateNodenameWarning
# BENAR: pisahkan DB Redis + global_keyprefix "<slug>:celery:" + CELERY_TASK_DEFAULT_QUEUE="<slug>" + -Q <slug> -n <slug>-worker@%H (lihat stack-redis)

# SALAH: hardcode queue di kode
crawl_page.apply_async(args=[url], queue="crawling")                  # pakai CELERY_TASK_ROUTES

# SALAH: tanpa time limit; satu task macet menahan worker selamanya
# SALAH: task berat memakai default 300 detik; set time_limit/soft_time_limit per task

# SALAH: blocking .get() di view atau di dalam task
result = my_task.delay().get()

# SALAH: status task dibaca dari AsyncResult(task_id) yang dikirim klien (IDOR)
result = AsyncResult(request.GET["task_id"])
# BENAR: model status milik user, difilter user=request.user

# SALAH: dua proses beat
docker compose up -d --scale beat=2

# SALAH: pickle diaktifkan
CELERY_ACCEPT_CONTENT = ["json", "pickle"]

# SALAH: result backend untuk semua task (tabel/Redis membengkak)
# BENAR: CELERY_TASK_IGNORE_RESULT = True; ignore_result=False hanya di task yang perlu

# SALAH: visibility_timeout default (1 jam) dengan task atau ETA lebih lama:
# task dikirim ulang oleh broker saat masih berjalan -> eksekusi ganda

# SALAH: Flower dipublikasikan atau kredensial broker di argumen CLI
celery -A config flower --broker=redis://:password@host:6379/0

# SALAH: log args/kwargs task di handler kegagalan (data pribadi, token)

# SALAH: tidak memantau panjang queue dan healthcheck worker
```

---
