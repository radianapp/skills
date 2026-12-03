from django.urls import path

from . import views

app_name = "leave"
urlpatterns = [
    path("", views.leave_list, name="list"),
    path("create/", views.leave_create, name="create"),
    path("<uuid:pk>/", views.leave_detail, name="detail"),
]
