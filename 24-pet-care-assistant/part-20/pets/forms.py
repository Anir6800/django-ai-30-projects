from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Pet, Reminder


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


class PetForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Pet
        fields = ["name", "species", "breed", "birth_date", "weight", "notes"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_birth_date(self):
        birth_date = self.cleaned_data["birth_date"]
        today = timezone.localdate()
        if birth_date > today:
            raise forms.ValidationError("The birthday cannot be in the future.")
        if birth_date.year < today.year - 60:
            raise forms.ValidationError("Please check the year.")
        return birth_date

    def clean_weight(self):
        weight = self.cleaned_data["weight"]
        if not 0 < weight <= 120:
            raise forms.ValidationError("The weight must be more than 0 and at most 120 kg.")
        return weight


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ReminderForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["kind", "title", "due_at", "repeat"]
        widgets = {
            "due_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def clean_due_at(self):
        due_at = self.cleaned_data["due_at"]
        if due_at < timezone.now():
            raise forms.ValidationError("Please choose a time in the future.")
        return due_at


class EmailForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["email"]
        help_texts = {"email": "We send your reminders here. Leave it empty to get no emails."}
