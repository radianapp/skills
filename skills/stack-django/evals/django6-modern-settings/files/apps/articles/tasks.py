from celery import shared_task

from .models import Article


@shared_task(bind=True, max_retries=3, autoretry_for=(Exception,), retry_backoff=True)
def export_article(self, article_id):
    try:
        Article.objects.get(pk=article_id)
    except Exception as exc:
        raise self.retry(exc=exc)
