from django import forms


class SignupForm(forms.Form):
    name = forms.CharField(label="Nama lengkap", help_text="Sesuai KTP")
    email = forms.EmailField(label="Email")
    role = forms.ChoiceField(label="Peran", choices=[("a", "Anggota"), ("b", "Admin")], widget=forms.RadioSelect)
