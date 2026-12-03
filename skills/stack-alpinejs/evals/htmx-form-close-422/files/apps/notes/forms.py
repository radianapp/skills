from django import forms


class NoteForm(forms.Form):
    title = forms.CharField(max_length=120, label="Judul")
    body = forms.CharField(widget=forms.Textarea, label="Isi")
