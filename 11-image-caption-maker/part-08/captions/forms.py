from django import forms

from .models import Post


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class PostForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "topic", "mood", "caption", "hashtags"]
        help_texts = {"hashtags": "Example: #travel #weekend"}
        widgets = {"caption": forms.Textarea(attrs={"rows": 3})}
