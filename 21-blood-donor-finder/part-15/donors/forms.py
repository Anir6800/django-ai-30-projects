from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Donor, Need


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


class NeedForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Need
        fields = ["blood_group", "units", "hospital", "needed_by", "lat", "lng"]
        widgets = {"needed_by": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def clean_units(self):
        units = self.cleaned_data["units"]
        if not 1 <= units <= 10:
            raise forms.ValidationError("Please enter 1 to 10 units.")
        return units

    def clean_needed_by(self):
        day = self.cleaned_data["needed_by"]
        if day < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return day

    def clean(self):
        data = super().clean()
        if abs(data.get("lat") or 0) > 90 or abs(data.get("lng") or 0) > 180:
            raise forms.ValidationError("This position is not on the map.")
        return data
