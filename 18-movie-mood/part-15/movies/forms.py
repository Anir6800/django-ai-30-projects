from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import GENRES, LANGUAGES, MOODS, Movie, WatchItem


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


class PickForm(BootstrapMixin, forms.Form):
    TIMES = [("", "Any length"), (100, "Up to 100 minutes"),
             (120, "Up to 2 hours"), (150, "Up to 2.5 hours")]

    moods = forms.MultipleChoiceField(
        choices=MOODS, required=False, widget=forms.CheckboxSelectMultiple,
        label="What kind of film do you want?",
    )
    genre = forms.ChoiceField(choices=[("", "Any genre")] + GENRES, required=False)
    language = forms.ChoiceField(choices=[("", "Any language")] + LANGUAGES, required=False)
    max_minutes = forms.TypedChoiceField(
        choices=TIMES, coerce=int, empty_value=None, required=False, label="Your free time",
    )

    def clean(self):
        data = super().clean()
        if not self.errors and not any(data.values()):
            raise forms.ValidationError("Choose a mood, genre, language or time first.")
        return data
