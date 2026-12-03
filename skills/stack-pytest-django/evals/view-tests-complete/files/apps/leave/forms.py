from django import forms

from .models import LeaveRequest


class LeaveForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["start", "end", "reason"]

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["end"] < data["start"]:
            raise forms.ValidationError("Tanggal selesai harus setelah tanggal mulai.")
        return data
