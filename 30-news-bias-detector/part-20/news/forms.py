from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Article, Category
from .services.rss import FeedError, read_feed


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ArticleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "source_name", "category", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 10})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class FeedForm(BootstrapMixin, forms.Form):
    category = forms.ModelChoiceField(Category.objects.all())
    feed = forms.CharField(
        label="RSS text", max_length=200000, widget=forms.Textarea(attrs={"rows": 12}),
        help_text="Open the feed in your browser, view the page source, and copy everything.",
    )

    def clean_feed(self):
        try:
            return read_feed(self.cleaned_data["feed"])
        except FeedError as error:
            raise forms.ValidationError(str(error))
