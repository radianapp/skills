from django.db import models


class Order(models.Model):
    status = models.CharField(max_length=16, default="paid")
    total = models.DecimalField(max_digits=12, decimal_places=2)
    email = models.EmailField()
