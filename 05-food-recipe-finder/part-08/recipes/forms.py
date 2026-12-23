from django import forms

from .models import Recipe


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
