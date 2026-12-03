# Contoh Python per Pola

Contoh memakai Django 5.2/Python agar konkret; padankan ke framework lain. Bentuk envelope
API dan gaya kode error di proyek nyata mengikuti `AGENTS.md` atau skill `stack-*`.

## 1. Guard clause
```python
# services.py: melempar error domain, bukan error HTTP. View yang memetakannya ke status.
def approve_leave(request_id: int, approver: User) -> LeaveRequest:
    leave = LeaveRequest.objects.filter(pk=request_id).first()
    if leave is None:
        raise DomainError("leave_not_found", "Pengajuan tidak ditemukan")
    if not approver.can_approve(leave):
        raise DomainError("not_leave_approver", "Bukan atasan pemohon")
    if leave.status != LeaveStatus.PENDING:
        raise DomainError("leave_not_pending", "Pengajuan sudah diproses")
    return leave.approve(by=approver)
```

## 2. Nama bisnis di query
```python
class UserQuerySet(models.QuerySet):
    def eligible_for_reactivation(self):
        return self.filter(is_active=False, last_login__gte=now() - timedelta(days=180))
```

## 3. Adapter
```python
@dataclass(frozen=True)
class PaymentReceipt:
    external_id: str
    amount: Decimal
    paid_at: datetime

def receipt_from_gateway(payload: dict) -> PaymentReceipt:
    return PaymentReceipt(payload["id"], Decimal(payload["gross_amount"]), parse(payload["settled_at"]))
```

## 4. State
```python
class PaymentStatus(models.TextChoices):
    PENDING = "pending"; CAPTURED = "captured"; REFUNDED = "refunded"

class Payment(models.Model):
    status = models.CharField(max_length=16, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    receipt_id = models.CharField(max_length=64, blank=True)

    class Meta:
        # Django >= 5.1 memakai condition=; check= sudah deprecated dan dihapus di Django 6.0.
        constraints = [models.CheckConstraint(
            condition=~models.Q(status=PaymentStatus.CAPTURED) | ~models.Q(receipt_id=""),
            name="captured_has_receipt")]

    def capture(self, receipt_id: str) -> None:
        if self.status != PaymentStatus.PENDING:
            raise DomainError("PAYMENT_NOT_PENDING", "Hanya pembayaran pending yang bisa di-capture")
        self.status, self.receipt_id = PaymentStatus.CAPTURED, receipt_id
        self.save(update_fields=["status", "receipt_id"])
```

## 5. Keputusan sebagai fungsi murni
```python
@dataclass(frozen=True)
class RefundEligibility:
    allowed: bool
    reason: str

def refund_eligibility(order: Order, today: date) -> RefundEligibility:
    if order.delivered_at is None:
        return RefundEligibility(False, "Belum diterima")
    if (today - order.delivered_at.date()).days > 14:
        return RefundEligibility(False, "Lewat 14 hari")
    return RefundEligibility(True, "")


# Service: putuskan, ubah data secara atomik, efek samping setelah commit.
def refund_order(order_id: int, amount: Decimal, today: date) -> Order:
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order_id)  # kunci baris: cegah refund ganda
        decision = refund_eligibility(order, today)
        if not decision.allowed:
            raise DomainError("order_not_refundable", decision.reason)
        order.mark_refunded(amount)  # method transisi status
        transaction.on_commit(lambda: send_refund_email.delay(order.pk))
    return order
```

## 6. Error domain
```python
class DomainError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.code, self.message, self.details = code, message, details or {}

logger.warning("Refund ditolak", extra={"order_id": order.pk, "code": err.code})

# View: petakan error domain ke HTTP; bentuk body mengikuti envelope proyek.
STATUS_BY_CODE = {"order_not_found": 404, "order_not_refundable": 409}

def error_response(err: DomainError, request_id: str) -> JsonResponse:
    body = {"success": False, "message": err.message, "data": None,
            "errors": {"code": err.code, "details": err.details}, "meta": {"request_id": request_id}}
    return JsonResponse(body, status=STATUS_BY_CODE.get(err.code, 400))
```

## 7. Pecahan commit
```text
refactor(payment): pindahkan parsing payload ke adapter   (tanpa perubahan perilaku)
feat(payment): aturan refund 14 hari + test
feat(payment): endpoint refund memakai aturan baru
```
