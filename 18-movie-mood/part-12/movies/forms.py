from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import MOODS, Movie, WatchItem


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-control"
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                css = "choice-list"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            elif isinstance(field.widget, forms.Select):
                css = "form-select"
            field.widget.attrs["class"] = css


class MovieForm(BootstrapMixin, forms.ModelForm):
    moods = forms.MultipleChoiceField(choices=MOODS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Movie
        fields = [
            "title", "genre", "moods", "language", "minutes", "year", "description",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["moods"] = self.instance.mood_list()

    def clean_moods(self):
        return ", ".join(self.cleaned_data["moods"])

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 30:
            raise forms.ValidationError("Please describe the film in at least 30 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class WatchForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = WatchItem
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "watched":
            raise forms.ValidationError("You can rate a film only after you watch it.")
        return data
