from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import OCCASIONS, City, ClothingItem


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


class ItemForm(BootstrapMixin, forms.ModelForm):
    occasions = forms.MultipleChoiceField(
        choices=OCCASIONS, widget=forms.CheckboxSelectMultiple, label="Good for",
    )

    class Meta:
        model = ClothingItem
        fields = ["name", "kind", "colour", "warmth", "rain_safe", "occasions"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["occasions"] = self.instance.occasion_list()

    def clean_occasions(self):
        return ", ".join(self.cleaned_data["occasions"])

    def clean(self):
        data = super().clean()
        if data.get("kind") == "accessory" and data.get("warmth") == 5:
            raise forms.ValidationError("For an accessory, choose warmth 4 or less.")
        return data

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 3:
            raise forms.ValidationError("Please write a clear name, for example Blue Jeans.")
        return name


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class WeatherForm(BootstrapMixin, forms.Form):
    city = forms.ModelChoiceField(City.objects.all(), empty_label="Choose a city")
    source = forms.ChoiceField(
        choices=[("live", "Live weather (Open-Meteo)"), ("sample", "Sample weather (demo)")],
        label="Weather",
    )


class OutfitForm(WeatherForm):
    occasion = forms.ChoiceField(choices=OCCASIONS)
    only_mine = forms.BooleanField(
        required=False, label="Use only my own clothes",
        help_text="Leave empty to use the sample wardrobe too.",
    )
