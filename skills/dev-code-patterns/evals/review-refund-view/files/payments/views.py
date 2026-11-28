import json

from django.core.mail import send_mail
from django.http import JsonResponse

from .models import Order


def refund(request, order_id):
    try:
        data = json.loads(request.body)
        result = Order.objects.get(pk=order_id)
        if result.status == "paid":
            if data["transaction_status"] == "settlement":
                if float(data["gross_amount"]) <= float(result.total):
                    result.status = "refunded"
                    result.save()
                    send_mail("Refund", "Refund diproses", "noreply@example.com", [result.email])
                    return JsonResponse({"ok": True})
        return JsonResponse({"error": "gagal"}, status=400)
    except Exception:
        return JsonResponse({"error": "gagal"}, status=500)
