from django.db import models


class LeaveRequest(models.Model):
    employee = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    start = models.DateField()
    end = models.DateField()
    status = models.CharField(max_length=16, default="pending")
