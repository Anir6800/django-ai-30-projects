from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import ALLERGIES, FoodProfile, Recipe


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


class RecipeForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ["title", "diet", "minutes", "servings", "ingredients", "steps"]
        widgets = {
            "ingredients": forms.Textarea(attrs={"rows": 6}),
            "steps": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_minutes(self):
        minutes = self.cleaned_data["minutes"]
        if not 1 <= minutes <= 600:
            raise forms.ValidationError("Please enter 1 to 600 minutes.")
        return minutes

    def clean_ingredients(self):
        text = self.cleaned_data["ingredients"]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) < 2:
            raise forms.ValidationError("Write at least 2 ingredients, one on each line.")
        return "\n".join(lines)


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class FoodProfileForm(BootstrapMixin, forms.ModelForm):
    allergies = forms.MultipleChoiceField(
        choices=ALLERGIES, required=False, widget=forms.CheckboxSelectMultiple,
        help_text="Recipes with these foods will be hidden.",
    )

    class Meta:
        model = FoodProfile
        fields = ["diet", "allergies", "staples"]
