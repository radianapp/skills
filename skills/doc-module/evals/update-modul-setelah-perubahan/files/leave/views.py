from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LeaveForm
from .models import LeaveRequest
from .services import decide_leave, submit_leave


@login_required
def leave_list(request):
    return render(request, "leave/list.html", {"items": request.user.leaverequest_set.all()})


@login_required
def leave_new(request):
    form = LeaveForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            submit_leave(request.user, form.cleaned_data["start"], form.cleaned_data["end"])
        except ValueError as exc:
            form.add_error(None, str(exc))
        else:
            return redirect("leave:list")
    return render(request, "leave/new.html", {"form": form}, status=422 if form.errors else 200)


@login_required
@require_POST
def leave_decide(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    decide_leave(leave, request.user, approve=request.POST.get("action") == "approve")
    return redirect("leave:list")
