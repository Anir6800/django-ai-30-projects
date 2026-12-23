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
