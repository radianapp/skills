from django import forms


class PersonForm(forms.Form):
    name = forms.CharField(label="Nama")
    email = forms.EmailField(label="Email")
    notes = forms.CharField(label="Catatan", widget=forms.Textarea, required=False)
