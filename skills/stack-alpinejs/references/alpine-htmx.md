# Alpine + HTMX

## Menutup form setelah sukses

```js
Alpine.data("noteForm", () => ({
  open: true,
  close(e) { if (e.detail.xhr.status < 300) this.open = false; },
}));
```

```html
<div x-data="noteForm">
  <form hx-post="{% url 'note-create' %}" hx-target="#notes" hx-swap="beforeend"
        x-show="open" @htmx:after-request="close">
    {% csrf_token %}...
  </form>
</div>
```

`@htmx:after-request="close"` memanggil method dengan event sebagai argumen. Nama
kebab-case dibaca Alpine dengan benar (terbukti).

## Jebakan: detail.successful pada 422

Dengan `responseHandling` dari `stack-htmx` (`422` → `swap:true, error:false`),
`e.detail.successful` bernilai **true** untuk 422. Memakainya untuk menutup form
membuat form hilang saat validasi gagal (terbukti di tes). Pakai `e.detail.xhr.status`.
Alternatif: server mengirim `HX-Trigger` saat sukses dan Alpine mendengarkan event itu
dengan `@form-saved.window="close"`.

## Fragmen hasil swap

Elemen ber-`x-data` yang datang lewat swap HTMX diinisialisasi otomatis oleh Alpine
(terbukti: `<li x-data="tabs">` dari respons POST langsung aktif). Komponen sudah
terdaftar di halaman induk, jadi fragmen tidak perlu memuat script.

## Aturan

- State UI (buka/tutup) di Alpine; data dan validasi di server lewat HTMX.
- Jangan `fetch` dari Alpine bila HTMX dipakai.
- Jangan membungkus seluruh halaman dalam satu `x-data` besar; satu komponen kecil per
  widget supaya swap tidak menimpa state yang tidak terkait.
- `htmx.config.allowEval=false` tidak memengaruhi Alpine; keduanya dikonfigurasi terpisah.
