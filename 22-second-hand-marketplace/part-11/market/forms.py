from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Product


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["title", "category", "condition", "age_years", "original_price",
                  "price", "area", "description", "contact"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_price(self):
        price = self.cleaned_data["price"]
        original_price = self.cleaned_data.get("original_price")
        if original_price and price > original_price:
            raise forms.ValidationError("A used item cannot cost more than a new one.")
        return price


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
