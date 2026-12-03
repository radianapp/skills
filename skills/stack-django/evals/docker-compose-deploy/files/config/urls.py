from django.contrib import admin
from django.urls import path

from apps.articles import views as article_views
from apps.core.views import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("articles/", article_views.article_list, name="article_list"),
    path("articles/create/", article_views.article_create, name="article_create"),
]
