from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Invoice
from .tasks import send_invoice_email


@receiver(post_save, sender=Invoice)
def queue_email(sender, instance, created, **kwargs):
    if created:
        transaction.on_commit(lambda: send_invoice_email.delay(instance.pk))
