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


class PracticeForm(BootstrapMixin, forms.Form):
    said = forms.CharField(
        label="What the browser heard", max_length=300,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    by_voice = forms.BooleanField(required=False, widget=forms.HiddenInput())
