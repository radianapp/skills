from django.db import models


class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        APPROVED = "approved"
        REJECTED = "rejected"

    employee = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    approver = models.ForeignKey("auth.User", null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name="approved_leaves")
    start = models.DateField()
    end = models.DateField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)

    class Meta:
        permissions = [("approve_leaverequest", "Boleh menyetujui cuti")]
