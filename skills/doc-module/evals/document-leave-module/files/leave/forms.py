from django import forms


class LeaveForm(forms.Form):
    start = forms.DateField()
    end = forms.DateField()
