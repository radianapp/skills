# Aturan proyek

- Django 5.2, Python 3.12.
- Semua response error API memakai envelope proyek:
  `{"success": false, "message": "<pesan>", "data": null, "errors": {"code": "<kode_snake_case>", "details": {}}, "meta": {"request_id": "<id>"}}`
- Kode error memakai huruf kecil snake_case (mis. `order_not_refundable`).
- Logika bisnis di `payments/services.py`; view hanya parsing input dan memetakan hasil ke response.
- Test di `tests/` memakai pytest.
