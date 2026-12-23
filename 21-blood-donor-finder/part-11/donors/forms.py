from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Donor


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                continue
            css = "form-control"
            if isinstance(field.widget, forms.Select):
                css = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            field.widget.attrs["class"] = css


class DonorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Donor
        fields = ["name", "blood_group", "area", "phone", "last_donation",
                  "gap_days", "available", "consent"]
        widgets = {
            "last_donation": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "phone": forms.TextInput(attrs={"inputmode": "numeric"}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if len(phone) != 10 or not phone.isdigit():
            raise forms.ValidationError("Please write a 10-digit phone number.")
        return phone

    def clean_last_donation(self):
        day = self.cleaned_data["last_donation"]
        if day and day > timezone.localdate():
            raise forms.ValidationError("This date is in the future.")
        return day

    def clean_consent(self):
        if not self.cleaned_data["consent"]:
            raise forms.ValidationError("We can list you only with your permission.")
        return True


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
