from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LeaveForm
from .services import submit_leave


@login_required
def leave_list(request):
    return render(request, "leave/list.html", {"items": request.user.leaverequest_set.all()})


@login_required
def leave_new(request):
    form = LeaveForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        submit_leave(request.user, form.cleaned_data["start"], form.cleaned_data["end"])
        return redirect("leave:list")
    return render(request, "leave/new.html", {"form": form}, status=422 if form.errors else 200)
