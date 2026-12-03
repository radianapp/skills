from django.urls import path

from . import views

app_name = "invoices"
urlpatterns = [path("invoices/<int:pk>/pdf/", views.invoice_pdf, name="pdf")]
