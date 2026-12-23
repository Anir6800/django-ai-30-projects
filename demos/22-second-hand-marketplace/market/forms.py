from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Product, ProductPhoto
from .services.photos import PhotoError, make_copy, open_photo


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


class PhotoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProductPhoto
        fields = ["photo"]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        if self.instance.product.photos.count() >= ProductPhoto.MAX_PER_PRODUCT:
            raise forms.ValidationError("A product can have 4 photos. Delete one first.")
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))


class OfferForm(BootstrapMixin, forms.Form):
    amount = forms.IntegerField(min_value=1, label="Your price", help_text="In rupees")
