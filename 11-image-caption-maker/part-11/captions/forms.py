import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Post


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"

MAX_HASHTAGS = 10


def tidy_hashtags(text):
    """Turns "travel, #Trip travel" into "#travel #trip"."""
    words = re.findall(r"\w+", text.lower())
    return [f"#{word}" for word in dict.fromkeys(words)]  # dict.fromkeys removes repeats


class PostForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "topic", "mood", "caption", "hashtags"]
        help_texts = {"hashtags": "Example: #travel #weekend"}
        widgets = {"caption": forms.Textarea(attrs={"rows": 3})}

    def clean_hashtags(self):
        tags = tidy_hashtags(self.cleaned_data["hashtags"])
        if len(tags) > MAX_HASHTAGS:
            raise forms.ValidationError(f"Please use at most {MAX_HASHTAGS} hashtags.")
        return " ".join(tags)


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
