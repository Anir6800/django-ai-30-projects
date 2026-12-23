from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Review


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ["product", "rating", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 6})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
