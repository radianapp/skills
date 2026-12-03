from django import forms


class ItemForm(forms.Form):
    name = forms.CharField(max_length=60, label="Nama", help_text="Maksimal 60 karakter")
