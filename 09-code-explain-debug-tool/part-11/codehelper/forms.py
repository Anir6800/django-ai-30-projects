from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Snippet


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class SnippetForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Snippet
        fields = ["title", "goal", "code"]
        widgets = {"code": forms.Textarea(attrs={"rows": 10})}

    def clean_code(self):
        code = self.cleaned_data["code"].replace("\r\n", "\n")
        if len(code) < 5:
            raise forms.ValidationError("Please write at least 5 characters of code.")
        return code


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
