from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Phrase


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class PhraseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Phrase
        fields = ["language", "level", "text", "meaning"]
        widgets = {"text": forms.TextInput(attrs={"placeholder": "Good morning"})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 2:
            raise forms.ValidationError("Please write at least 2 words.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
