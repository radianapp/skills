import requests
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Invoice


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_invoice_email(self, invoice_id):
    invoice = Invoice.objects.get(pk=invoice_id)
    try:
        requests.post(
            settings.PAYMENT_URL,
            json={"invoice": invoice.pk, "amount": str(invoice.amount)},
            headers={"Authorization": f"Bearer {settings.PAYMENT_API_KEY}"},
            timeout=10,
        )
        send_mail("Faktur Anda", f"Total {invoice.amount}", settings.DEFAULT_FROM_EMAIL,
                  [invoice.customer.email])
    except requests.RequestException as exc:
        raise self.retry(exc=exc)
    invoice.emailed_at = timezone.now()
    invoice.save(update_fields=["emailed_at"])
