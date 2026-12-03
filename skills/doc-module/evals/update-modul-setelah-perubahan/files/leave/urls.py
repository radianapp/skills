from django.urls import path

from . import views

app_name = "leave"
urlpatterns = [
    path("leave/", views.leave_list, name="list"),
    path("leave/new/", views.leave_new, name="new"),
    path("leave/<int:pk>/decide/", views.leave_decide, name="decide"),
]
