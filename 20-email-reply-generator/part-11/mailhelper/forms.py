import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import EmailTemplate

# These words can stand in { } inside a template. The app fills them.
PLACEHOLDERS = {"name", "topic", "points"}


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class TemplateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = EmailTemplate
        fields = ["name", "intent", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 8})}
        help_texts = {
            "body": "Write {points} where your answer should go. You can also use {name} and {topic}.",
        }

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        names = set(re.findall(r"\{(\w+)\}", body))
        if "points" not in names:
            raise forms.ValidationError("Write {points} where your own answer should go.")
        if names - PLACEHOLDERS:
            raise forms.ValidationError("Use only {name}, {topic} and {points}.")
        return body


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
