from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LeaveForm
from .models import LeaveRequest


@login_required
def leave_list(request):
    items = LeaveRequest.objects.filter(employee=request.user)
    return render(request, "leave/list.html", {"items": items, "form": LeaveForm()})


@login_required
@require_POST
def leave_create(request):
    form = LeaveForm(request.POST)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.employee = request.user
        obj.save()
        if request.htmx:
            return render(request, "leave/list.html#item", {"item": obj})
        return redirect("leave:list")
    return render(request, "leave/list.html#form", {"form": form}, status=422)


@login_required
def leave_detail(request, pk):
    obj = get_object_or_404(LeaveRequest, pk=pk, employee=request.user)
    return render(request, "leave/detail.html", {"item": obj})
