import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Post
from .services.photos import PhotoError, make_copy, open_photo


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
        fields = ["title", "topic", "mood", "photo", "caption", "hashtags"]
        help_texts = {
            "caption": "Leave it empty if you want suggestions.",
            "hashtags": "Example: #travel #weekend",
        }
        widgets = {
            "caption": forms.Textarea(attrs={"rows": 3}),
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
        }

    def clean_hashtags(self):
        tags = tidy_hashtags(self.cleaned_data["hashtags"])
        if len(tags) > MAX_HASHTAGS:
            raise forms.ValidationError(f"Please use at most {MAX_HASHTAGS} hashtags.")
        return " ".join(tags)

    def clean_photo(self):
        file = self.cleaned_data["photo"]
        if "photo" not in self.changed_data or not file:
            return file  # no new photo was chosen
        try:
            return make_copy(open_photo(file))
        except PhotoError as error:
            raise forms.ValidationError(str(error))


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
