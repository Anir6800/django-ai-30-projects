from django import forms

from .models import MOODS, Movie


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
