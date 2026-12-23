from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Entry


class BootstrapMixin:
    """Adds CSS classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxSelectMultiple, forms.RadioSelect)):
                css = "choice-list"
            elif isinstance(widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            elif isinstance(widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = css


class EntryForm(BootstrapMixin, forms.ModelForm):
    mood = forms.TypedChoiceField(
        label="How are you?", choices=Entry.MOODS, coerce=int, widget=forms.RadioSelect)
    feelings = forms.MultipleChoiceField(
        choices=Entry.FEELINGS, required=False, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Entry
        fields = ["date", "mood", "feelings", "text"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "text": forms.Textarea(attrs={"rows": 6}),
        }
        labels = {"text": "What is on your mind?"}

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("This day is in the future. Choose an earlier day.")
        return date


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class PinForm(BootstrapMixin, forms.Form):
    pin = forms.RegexField(
        r"^\d{4,8}$", label="New PIN", widget=forms.PasswordInput,
        help_text="4 to 8 numbers. Do not use your birthday.",
        error_messages={"invalid": "Use 4 to 8 numbers."},
    )
    again = forms.CharField(label="New PIN again", widget=forms.PasswordInput)

    def clean(self):
        data = super().clean()
        if data.get("pin") and data["pin"] != data.get("again"):
            raise forms.ValidationError("The two PINs are not the same.")
        return data


class UnlockForm(BootstrapMixin, forms.Form):
    pin = forms.CharField(label="PIN", max_length=8, widget=forms.PasswordInput)


class PasswordForm(BootstrapMixin, forms.Form):
    """Asks for the account password again before an important step."""
    password = forms.CharField(label="Account password", widget=forms.PasswordInput)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password(self):
        if not self.user.check_password(self.cleaned_data["password"]):
            raise forms.ValidationError("This password is not correct.")
        return self.cleaned_data["password"]


class ReflectForm(forms.Form):
    allow_ai = forms.BooleanField(required=False)
