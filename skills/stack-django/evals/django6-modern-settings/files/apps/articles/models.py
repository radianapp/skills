from django.db import models


class Article(models.Model):
    title = models.CharField(max_length=255)
    views = models.IntegerField(default=0)

    class Meta:
        constraints = [models.CheckConstraint(check=models.Q(views__gte=0), name="views_non_negative")]


class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    body = models.TextField()
