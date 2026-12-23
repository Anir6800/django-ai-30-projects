from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Draft

MAX_CHARS = 3000


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class DraftForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Draft
        fields = ["title", "tone", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 8, "maxlength": MAX_CHARS})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 3:
            raise forms.ValidationError("Please write at least 3 words.")
        if len(text) > MAX_CHARS:
            raise forms.ValidationError(f"Please keep the text under {MAX_CHARS} characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class RewriteForm(BootstrapMixin, forms.Form):
    draft = forms.ModelChoiceField(queryset=Draft.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["draft"].queryset = Draft.objects.visible_to(user)
