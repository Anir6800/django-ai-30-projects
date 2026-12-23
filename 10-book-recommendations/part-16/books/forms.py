from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import GENRES, MOODS, Book, Reading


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


class BookForm(BootstrapMixin, forms.ModelForm):
    moods = forms.MultipleChoiceField(choices=MOODS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Book
        fields = ["title", "author", "genre", "moods", "year", "description"]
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
            raise forms.ValidationError("Please describe the book in at least 30 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ReadingForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reading
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "finished":
            raise forms.ValidationError("You can rate a book only after you finish it.")
        return data


class RecommendForm(BootstrapMixin, forms.Form):
    moods = forms.MultipleChoiceField(
        choices=MOODS, required=False, widget=forms.CheckboxSelectMultiple,
        label="What is your mood today?",
    )
    genre = forms.ChoiceField(
        choices=[("", "All genres")] + GENRES, required=False, label="Only this genre"
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        data = super().clean()
        has_liked = self.user.readings.filter(rating__gte=4).exists()
        if not data.get("moods") and not has_liked:
            raise forms.ValidationError("Choose a mood, or rate a book with 4 or 5 stars first.")
        return data
