from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Lecture


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class LectureForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Lecture
        fields = ["title", "subject", "transcript"]
        widgets = {"transcript": forms.Textarea(attrs={"rows": 10})}

    def clean_transcript(self):
        text = self.cleaned_data["transcript"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
