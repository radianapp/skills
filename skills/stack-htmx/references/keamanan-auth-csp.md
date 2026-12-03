# HTMX: Sesi Habis, CSP, Konten User, Cache, Test

Semua diuji: Chromium + HTMX 2.0.11, Django 6.1.3, django-htmx 1.29.0.

## 1. Sesi Habis: `htmx_login_required`

Diuji: dengan `@login_required` biasa, request HTMX diikuti 302 ke `/login/` dan **halaman login penuh masuk ke elemen target**. Dengan `HX-Redirect`, browser berpindah ke halaman login.

```python
# apps/core/htmx.py
from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django_htmx.http import HttpResponseClientRedirect

def htmx_login_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return view(request, *args, **kwargs)
        next_url = (request.htmx.current_url_abs_path if request.htmx else None) or request.get_full_path()
        login_redirect = redirect_to_login(next_url)       # menghormati LOGIN_URL dan encoding ?next=
        if request.htmx:
            return HttpResponseClientRedirect(login_redirect.url)
        return login_redirect
    return wrapper
```

Pakai di semua view yang melayani HTMX. Untuk 403 pada request HTMX, `htmx:responseError` di `htmx-init.js` menampilkan toast.

## 2. Content Security Policy (Django 6)

Diuji di bawah `script-src 'self'; style-src 'self'` tanpa `unsafe-eval` dan `unsafe-inline`:

| Fitur | Hasil |
|---|---|
| `hx-get`, `hx-post`, swap, OOB, `HX-Trigger`, `<dialog>` lewat `htmx-init.js` | Berfungsi |
| `hx-on:click="..."` | **Tidak jalan** (eval diblokir). Tanpa CSP, tombol yang sama jalan |
| Indikator HTMX default | Pelanggaran `style-src` karena `<style>` inline |
| `<script nonce="...">` inline | Jalan jika nonce cocok |

Konfigurasi yang konsisten:

```python
# config/settings/base.py
from django.utils.csp import CSP

MIDDLEWARE = [..., "django.middleware.csp.ContentSecurityPolicyMiddleware", ...]
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF, CSP.NONCE],
}
```

- `htmx-config` memakai `allowEval: false` dan `includeIndicatorStyles: false` (lihat `setup.md`).
- Tag `<meta name="htmx-config">` bukan skrip, tidak terkena CSP.
- Skrip inline yang wajib diberi `nonce="{{ csp_nonce }}"` (context processor `django.template.context_processors.csp`; nonce hanya dibuat jika dipakai di template); lebih baik pindahkan ke file statis.

## 3. Konten Buatan User: `hx-disable`

HTMX memproses atribut `hx-*` di HTML yang di-swap. Jika konten user lolos sebagai HTML, atribut `hx-*` di dalamnya aktif.

```html
<div class="user-content" hx-disable>{{ comment.body }}</div>   {# auto-escape Django tetap aktif #}
```

Diuji: tombol `hx-get` di dalam `hx-disable` tidak mengirim request. Jangan memakai `|safe` pada input user. `allowScriptTags: false` dan `selfRequestsOnly: true` di `htmx-config` menambah lapisan: skrip di respons tidak dieksekusi dan request lintas origin ditolak.

## 4. Cache dan Back Button

Jika satu URL melayani halaman penuh dan fragment, tanpa `Vary` cache bisa menyajikan fragment sebagai halaman:

```python
from django.views.decorators.vary import vary_on_headers

@vary_on_headers("HX-Request")
def item_list(request): ...
```

Diuji: respons memuat `Vary: HX-Request, Cookie`. Alternatif: URL fragment terpisah dari URL halaman.

## 5. Test

Test endpoint HTMX di Django memakai `HTTP_HX_REQUEST="true"` (lihat `stack-pytest-django`, `references/pola-test.md`). Minimal per endpoint:

```python
def test_list_partial_vs_full(client_logged_in):
    full = client_logged_in.get(url)
    part = client_logged_in.get(url, HTTP_HX_REQUEST="true")
    assert "<html" in full.content.decode()
    assert "<html" not in part.content.decode()

def test_create_invalid_422(client_logged_in):
    r = client_logged_in.post(url, {"name": ""}, HTTP_HX_REQUEST="true")
    assert r.status_code == 422 and "errorlist" in r.content.decode()

def test_anon_htmx_gets_hx_redirect(client):
    r = client.get(url, HTTP_HX_REQUEST="true")
    assert r.status_code == 200 and r["HX-Redirect"].startswith("/login/")
```

Perilaku di browser (swap terjadi, modal terbuka) tidak tercakup test Django; lihat `qa-uat-release` untuk E2E.
