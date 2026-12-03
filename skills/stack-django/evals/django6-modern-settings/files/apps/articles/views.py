from django.shortcuts import render

from .models import Comment


def comment_list(request):
    comments = Comment.objects.select_related().all()
    return render(request, "comments.html", {"comments": comments})
