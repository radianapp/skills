# Celery: Beat, Canvas, Multi-Node, Monitoring, HTMX

## 6. Scheduled Tasks: Celery Beat

### Scheduler Bawaan dengan File Jadwal di Volume

`django-celery-beat` (`DatabaseScheduler`) tidak dipakai: versi 2.9.0 membatasi `Django<6.1`, jadi tidak bisa di-install bersama Django 6.1+. Jadwal ditulis di kode (ikut review dan versi Git), beat memakai scheduler bawaan.

```python
# config/settings/base.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "bersihkan-job-lama": {
        "task": "apps.jobs.tasks.cleanup_old_jobs",       # path LENGKAP modul task
        "schedule": crontab(hour=2, minute=0),
    },
    "ulang-webhook-gagal": {
        "task": "apps.payments.tasks.retry_failed_webhooks",
        "schedule": 300.0,                                # tiap 5 menit (detik)
    },
}
```

```bash
celery -A config beat -l INFO --schedule /app/run/celerybeat-schedule
```

Diuji dengan beat dan worker sungguhan: beat mengirim task terjadwal, worker menjalankannya. Beat membuat beberapa file dengan awalan `--schedule` (SQLite, termasuk `-shm` dan `-wal`), jadi **volume harus berupa folder** (`/app/run`), bukan satu file, dan harus dapat ditulis user non-root.

Aturan:

- **Tepat satu proses beat** untuk seluruh sistem. Dua beat = setiap task terjadwal berjalan dua kali. Jangan `--scale beat=2`.
- Task terjadwal tetap harus idempoten (beat bisa mengirim ulang setelah restart di sekitar waktu jadwal).
- Nama task di jadwal harus sama persis dengan nama terdaftar (`apps.jobs.tasks.cleanup_old_jobs`); salah nama membuat worker mencatat `unregistered task` dan jadwal tidak jalan. Cek dengan `celery -A config inspect registered`.
- `CELERY_TIMEZONE` memengaruhi `crontab`; dengan `CELERY_ENABLE_UTC = True` jadwal dihitung di zona itu lalu dikonversi.
- Jadwal yang perlu diubah non-developer: cari paket yang sudah mendukung Django versi proyek, catat di ADR; jangan memaksa override resolver. Alternatif ringan: simpan pengaturan (jam, aktif/tidak) di model dan baca di dalam task yang berjalan tiap menit.

---

## 7. Canvas: Chain, Group, Chord

```python
from celery import chain, chord, group

# Berurutan: output task sebelumnya menjadi argumen berikutnya
chain(fetch_page.s(url), extract_data.s(), save_to_database.s()).apply_async()

# Paralel
group(fetch_page.s(url) for url in url_list).apply_async()

# Paralel + callback setelah SEMUA selesai
chord((scrape_page.s(url) for url in urls), aggregate_results.s(run_id=str(run.id))).apply_async()
```

- `chord` **memerlukan result backend**, dan task di header chord memakai `ignore_result=False`. Hasil yang dibaca lewat `.get()` juga butuh backend. `chain` meneruskan return value lewat pesan sehingga tidak bergantung pada backend (belum diuji di sini; cek di staging bila memakai `ignore_result=True`). Ini bertentangan dengan default `CELERY_TASK_IGNORE_RESULT = True`; set per task, jangan global.
- Callback chord menerima daftar semua hasil. Kembalikan ID kecil, bukan data besar; simpan data di database dan kumpulkan di callback lewat `run_id`.
- Jangan `result.get()` pada hasil `group`/`chord` di view atau di dalam task (memblokir request atau worker, dan Celery menolak `get()` dalam task secara default).
- Untuk workflow yang perlu dilacak per langkah, simpan status tiap langkah di model (`WorkflowRun`, `WorkflowNode`) dan perbarui dari task, bukan membaca state canvas.

---

## 8. Multi-Node Worker

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def execute_workflow_node(self, node_id: str):
    node = WorkflowNode.objects.select_related("workflow").get(pk=node_id)
    try:
        node.output = NodeExecutorService.run(node)      # input dibaca dari DB, bukan dikirim lewat argumen
        node.status = "completed"
        node.save(update_fields=["output", "status"])
    except RecoverableError as exc:
        raise self.retry(exc=exc)
    except Exception:
        node.status = "failed"
        node.save(update_fields=["status"])
        raise
    if node.next_node_id:
        transaction.on_commit(lambda: execute_workflow_node.delay(str(node.next_node_id)))
```

- Node berikutnya dikirim setelah commit, dengan ID saja; data besar tidak lewat broker.
- Pisahkan worker untuk queue berat dan beri nama unik: `celery -A config worker -Q crawling -c 4 -n node-1@%h`. `--autoscale` boleh untuk beban fluktuatif, tetapi tetap dibatasi memori.
- Setiap node worker membutuhkan akses ke database dan broker; batasi lewat jaringan privat/firewall, bukan hanya password.

---

## 9. Monitoring

### Healthcheck Worker (dipakai Docker/systemd)

```bash
celery -A config inspect ping -t 5 -d worker@$HOSTNAME   # exit code 0 bila worker menjawab
```

Diuji dengan worker sungguhan (`pong`, `1 node online`). Perintah ini membutuhkan koneksi ke broker; kegagalan berarti worker mati atau broker tidak terjangkau.

### Flower

```bash
# Kredensial lewat environment, bukan argumen CLI (argumen terlihat di daftar proses)
export CELERY_BROKER_URL="$REDIS_URL"
export FLOWER_BASIC_AUTH="admin:<password-kuat>"
celery -A config flower --address=127.0.0.1 --port=5555 --url_prefix=flower
```

```nginx
location /flower/ {
    proxy_pass http://127.0.0.1:5555;      # tanpa path di akhir: url_prefix sudah menangani /flower/
    proxy_set_header Host $host;
    auth_basic "Restricted";
    auth_basic_user_file /etc/nginx/.htpasswd;
}
```

Flower hanya bind ke loopback atau jaringan internal compose, dan tidak pernah dipublikasikan tanpa autentikasi: ia bisa menjalankan, mencabut, dan melihat argumen task.

### Log Kegagalan

```python
from celery.signals import task_failure
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)


@task_failure.connect
def log_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    # Jangan log args/kwargs: bisa berisi data pribadi. Cukup nama task, id, dan tipe error.
    logger.error("Task %s [%s] gagal: %s", sender.name, task_id, type(exception).__name__)
```

### Kedalaman Queue

```bash
redis-cli -n 0 LLEN default
redis-cli -n 0 LLEN reports
```

Pasang alarm saat panjang queue naik terus atau saat umur task tertua melebihi batas. Queue yang menumpuk tanpa worker adalah gejala paling umum dari route yang tidak punya worker.

---

## 10. HTMX: Task Asinkron + Status Live

Status job disimpan di **model milik user**, bukan dibaca dari `AsyncResult(task_id)`. Alasannya: endpoint berbasis `task_id` bisa dibaca user lain (IDOR), butuh result backend, dan hasil kedaluwarsa. Diuji (22 test lolos, termasuk yang di bawah).

```python
# apps/jobs/views.py
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import ExportJob
from .tasks import generate_report


@login_required
@require_POST
def trigger_export(request):
    job = ExportJob.objects.create(user=request.user)
    # Kirim task SETELAH commit; kalau tidak, worker bisa menerima job_id sebelum barisnya terlihat
    transaction.on_commit(lambda: generate_report.delay(str(job.pk)))
    return render(request, "jobs/status.html#poll", {"job": job})


@login_required
def export_status(request, job_id):
    job = get_object_or_404(ExportJob, pk=job_id, user=request.user)  # milik user lain -> 404
    if job.status in (ExportJob.Status.DONE, ExportJob.Status.FAILED):
        response = render(request, "jobs/status.html#result", {"job": job})
        response.status_code = 286  # HTMX berhenti polling
        return response
    return render(request, "jobs/status.html#poll", {"job": job})
```

```html
<!-- templates/jobs/status.html (template partials, Django 6.0+) -->
{% partialdef poll inline %}
<div id="export-status" hx-get="{% url 'export_status' job.pk %}" hx-trigger="every 2s" hx-swap="outerHTML">Memproses...</div>
{% endpartialdef %}
{% partialdef result inline %}
<div id="export-status">{% if job.status == "done" %}Selesai: {{ job.result_path }}{% else %}Gagal. Coba lagi.{% endif %}</div>
{% endpartialdef %}
```

- Status `286` menghentikan polling HTMX. Pastikan `htmx-config` di base template (lihat `stack-django`) tidak menolak swap untuk 2xx.
- Untuk file hasil, sediakan view unduh terpisah yang memeriksa pemilik dan melayani dari storage (URL bertanda tangan S3/MinIO); jangan menaruh path internal di respons.
- Polling tanpa batas membebani server; tambahkan batas umur (job `PENDING` lebih dari N menit ditandai `FAILED` oleh task pembersih terjadwal).
- Kegagalan task harus mengubah status model ke `FAILED` (tangani di task atau lewat `task_failure`) supaya UI berhenti menunggu.

---
