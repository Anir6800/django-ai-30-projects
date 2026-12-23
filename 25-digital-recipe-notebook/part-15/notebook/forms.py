from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Ingredient, PlannedMeal, Recipe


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
        fields = ["title", "meal", "servings", "minutes", "steps"]
        widgets = {"steps": forms.Textarea(attrs={"rows": 6})}

    def clean_servings(self):
        servings = self.cleaned_data["servings"]
        if not 1 <= servings <= 50:
            raise forms.ValidationError("Servings must be from 1 to 50.")
        return servings

    def clean_steps(self):
        text = self.cleaned_data["steps"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please explain the steps in at least 20 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class IngredientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ["amount", "unit", "name"]


IngredientFormSet = forms.inlineformset_factory(
    Recipe, Ingredient, form=IngredientForm, extra=5, max_num=30
)


class PlanForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = PlannedMeal
        fields = ["date", "meal", "recipe", "servings"]
        widgets = {"date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipe"].queryset = Recipe.objects.visible_to(user)
