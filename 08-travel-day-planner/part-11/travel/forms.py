from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Place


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


class PlaceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Place
        fields = ["name", "city", "interest", "lat", "lng", "ticket",
                  "visit_minutes", "opens", "closes", "about"]
        widgets = {
            "opens": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "closes": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "about": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        data = super().clean()
        opens, closes = data.get("opens"), data.get("closes")
        if opens and closes and closes <= opens:
            self.add_error("closes", "Closing time must be after opening time.")
        if data.get("lat") is not None and not -90 <= data["lat"] <= 90:
            self.add_error("lat", "Latitude must be between -90 and 90.")
        if data.get("lng") is not None and not -180 <= data["lng"] <= 180:
            self.add_error("lng", "Longitude must be between -180 and 180.")
        return data


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
