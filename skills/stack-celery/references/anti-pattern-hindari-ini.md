# Celery: Anti-Pattern — Hindari Ini

## 11. Anti-Pattern — Hindari Ini

```python
# ❌ Task tanpa idempotency check — bahaya jika di-retry
@shared_task
def charge_customer(amount):
    stripe.charge(amount)  # ❌ retry = charge dua kali

# ❌ Retry semua exception tanpa pembedaan
@shared_task(bind=True, max_retries=10)
def risky_task(self):
    try:
        do_something()
    except Exception as exc:  # ❌ termasuk ValidationError ikut di-retry
        raise self.retry(exc=exc)

# ❌ Retry instan tanpa backoff — memperparah masalah saat service down
raise self.retry(exc=exc, countdown=0)  # ❌ langsung coba lagi, membanjiri service yang down

# ❌ Task berat di queue default — blok task ringan lain
@shared_task  # ❌ tidak ada queue routing untuk task crawling 10 menit
def crawl_entire_website(url):
    ...

# ❌ Hardcode nama queue di kode, bukan via config
crawl_page.apply_async(args=[url], queue="crawling")  # ❌ sebaiknya via CELERY_TASK_ROUTES

# ❌ Lupa CELERY_TASK_TIME_LIMIT — task bisa hang selamanya
# (tanpa time limit, worker bisa stuck di satu task buggy)

# ❌ Memanggil task secara synchronous menggunakan .get() di view
result = my_task.delay().get()  # ❌ ini block request-response cycle, sama saja sync

# ❌ Tidak monitoring queue depth — backlog menumpuk tanpa terdeteksi
```

---

