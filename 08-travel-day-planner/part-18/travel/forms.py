from datetime import datetime

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Interest, Place, Trip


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


class TripForm(BootstrapMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(
        choices=Interest.choices, widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = Trip
        fields = ["date", "start_time", "end_time", "budget", "interests",
                  "start_lat", "start_lng"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "end_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return date

    def clean(self):
        data = super().clean()
        start, end = data.get("start_time"), data.get("end_time")
        if start and end:
            day = timezone.localdate()
            hours = (datetime.combine(day, end) - datetime.combine(day, start)).total_seconds() / 3600
            if hours < 2:
                self.add_error("end_time", "Plan at least 2 hours, on the same day.")
        return data
