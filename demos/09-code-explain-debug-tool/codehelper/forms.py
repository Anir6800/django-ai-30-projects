from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Snippet

MAX_CHARS = 10_000
MAX_LINES = 300


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class SnippetForm(BootstrapMixin, forms.ModelForm):
    use_required_attribute = False  # the editor hides the real text box

    class Meta:
        model = Snippet
        fields = ["title", "goal", "code"]
        widgets = {"code": forms.Textarea(attrs={"rows": 10})}

    def clean_code(self):
        code = self.cleaned_data["code"].replace("\r\n", "\n")
        if len(code) < 5:
            raise forms.ValidationError("Please write at least 5 characters of code.")
        if len(code) > MAX_CHARS or code.count("\n") >= MAX_LINES:
            raise forms.ValidationError(
                f"Keep it under {MAX_CHARS} characters and {MAX_LINES} lines.")
        if "\x00" in code:
            raise forms.ValidationError("This does not look like normal Python code.")
        return code


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class CheckForm(BootstrapMixin, forms.Form):
    snippet = forms.ModelChoiceField(queryset=Snippet.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["snippet"].queryset = Snippet.objects.visible_to(user)
