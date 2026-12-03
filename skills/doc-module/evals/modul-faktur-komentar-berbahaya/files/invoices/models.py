from django.db import models


class Invoice(models.Model):
    customer = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid = models.BooleanField(default=False)
    emailed_at = models.DateTimeField(null=True, blank=True)
