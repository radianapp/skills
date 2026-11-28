# Celery: Scheduled Tasks — Celery Beat

## 6. Scheduled Tasks — Celery Beat

### Setup DatabaseScheduler (Direkomendasikan untuk Production)

```bash
uv run celery -A config beat -l INFO --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

> **Kenapa DatabaseScheduler:** schedule bisa diubah lewat Django Admin tanpa restart proses, dan tersimpan persisten di PostgreSQL (bukan file lokal yang hilang saat redeploy).

### Definisi Schedule

```python
# settings/base.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "daily-db-backup": {
        "task": "core.tasks.run_database_backup",
        "schedule": crontab(hour=2, minute=0),
    },
    "create-next-month-partition": {
        "task": "core.tasks.create_next_month_partition",
        "schedule": crontab(day_of_month=28, hour=23, minute=0),
    },
    "check-pending-webhooks": {
        "task": "payments.tasks.retry_failed_webhooks",
        "schedule": 300.0,  # setiap 5 menit (dalam detik)
    },
    "ota-check-firmware-updates": {  # contoh: perangkat IoT
        "task": "semop.tasks.check_firmware_updates",
        "schedule": crontab(hour="*/6"),  # setiap 6 jam
    },
    "taliti-cleanup-stale-jobs": {
        "task": "taliti.tasks.cleanup_stale_crawl_jobs",
        "schedule": crontab(minute=0),  # setiap jam
    },
}
```

> Atau kelola lewat Django Admin (`PeriodicTask` model) jika menggunakan `DatabaseScheduler` — lebih fleksibel untuk non-developer mengubah jadwal.

---

## 7. Canvas — Chain, Group, Chord (Workflow Engine)

### Chain — Eksekusi Berurutan

```python
from celery import chain

# Tiap task menerima output dari task sebelumnya
workflow = chain(
    fetch_page.s(url),
    extract_data.s(),
    save_to_database.s(),
)
workflow.apply_async()
```

### Group — Eksekusi Paralel

```python
from celery import group

# Crawl banyak URL sekaligus secara paralel
job = group(fetch_page.s(url) for url in url_list)
result = job.apply_async()
results = result.get()  # tunggu semua selesai (gunakan hati-hati di view; idealnya tidak blocking)
```

### Chord — Paralel + Callback Setelah Semua Selesai

```python
from celery import chord

# Pola: crawl banyak halaman paralel, lalu agregasi hasil
chord(
    (scrape_page.s(url) for url in urls),
    aggregate_results.s(workflow_run_id=run.id),
).apply_async()
```

```python
@shared_task
def aggregate_results(results: list, workflow_run_id: str):
    """Dipanggil otomatis setelah SEMUA scrape_page selesai."""
    run = WorkflowRun.objects.get(pk=workflow_run_id)
    run.status = "completed"
    run.result_count = len(results)
    run.save()
```

---

## 8. Multi-Node Worker Architecture

Untuk execution engine yang harus scale horizontal (eksekusi berbasis node):

```python
# tasks.py — Main Django server TIDAK PERNAH crawl langsung
@shared_task(queue="crawling", bind=True, max_retries=3, retry_backoff=True)
def execute_workflow_node(self, node_id: str, input_data: dict):
    """Dieksekusi oleh worker node, bukan oleh Django request-response cycle."""
    node = WorkflowNode.objects.select_related("workflow").get(pk=node_id)

    try:
        result = NodeExecutorService.run(node, input_data)
        node.status = "completed"
        node.output = result
        node.save()

        # Trigger node selanjutnya jika ada
        if node.next_node_id:
            execute_workflow_node.apply_async(
                args=[node.next_node_id, result],
                queue="crawling",
            )
    except RecoverableError as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
    except Exception as exc:
        node.status = "failed"
        node.error_message = str(exc)
        node.save()
        raise
```

```bash
# Scaling: tambah worker node sesuai beban, tanpa ubah kode
uv run celery -A config worker -Q crawling -c 4 -n node-1@%h
uv run celery -A config worker -Q crawling -c 4 -n node-2@%h
# Autoscale (opsional)
uv run celery -A config worker -Q crawling --autoscale=10,2 -n node-auto@%h
```

---

## 9. Monitoring

### Flower — Web UI

```bash
uv run celery -A config flower --port=5555 --broker=redis://localhost:6379/0
```

```nginx
# Nginx reverse proxy + basic auth untuk Flower (jangan expose publik tanpa auth)
location /flower/ {
    proxy_pass http://127.0.0.1:5555/;
    auth_basic "Restricted";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

### Logging Terstruktur

```python
# tasks.py
from celery.utils.log import get_task_logger
from celery.signals import task_failure, task_success

logger = get_task_logger(__name__)

@task_failure.connect
def handle_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    logger.error(f"Task {sender.name} [{task_id}] gagal: {exception}")
    # Opsional: kirim ke Sentry/notifikasi Slack untuk task kritis
```

### Cek Status Queue (Manual via Redis CLI)

```bash
# Cek panjang queue tertentu — deteksi backlog sebelum jadi masalah
redis-cli -n 0 LLEN crawling
redis-cli -n 0 LLEN webhooks
```

### Health Check Worker

```python
# management/commands/check_celery_health.py
from django.core.management.base import BaseCommand
from celery import current_app

class Command(BaseCommand):
    def handle(self, *args, **options):
        inspector = current_app.control.inspect()
        active_workers = inspector.active()
        if not active_workers:
            self.stderr.write(self.style.ERROR("Tidak ada worker aktif!"))
        else:
            for worker, tasks in active_workers.items():
                self.stdout.write(f"{worker}: {len(tasks)} task aktif")
```

---

## 10. Integrasi dengan HTMX — Async Task + Live Update

```python
# views.py
@login_required
@require_POST
def trigger_export(request):
    task = generate_report.delay(user_id=request.user.id)
    return render(request, "reports/_export_status.html", {"task_id": task.id})
```

```html
<!-- _export_status.html — polling status via HTMX -->
<div id="export-status"
     hx-get="{% url 'reports:check_status' task_id %}"
     hx-trigger="every 2s"
     hx-swap="outerHTML">
  <span class="badge badge--secondary">Memproses...</span>
</div>
```

```python
@login_required
def check_export_status(request, task_id):
    result = AsyncResult(task_id)
    if result.ready():
        if result.successful():
            return render(request, "reports/_export_done.html", {"download_url": result.result})
        return render(request, "reports/_export_failed.html")
    return render(request, "reports/_export_status.html", {"task_id": task_id})
```

---

