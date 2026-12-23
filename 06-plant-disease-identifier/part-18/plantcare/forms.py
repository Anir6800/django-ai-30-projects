from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Disease, LeafPhoto
from .services.photos import PhotoError, make_copy, open_photo


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class DiseaseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Disease
        fields = ["crop", "name", "main_sign", "signs", "care"]
        widgets = {
            "signs": forms.Textarea(attrs={"rows": 3}),
            "care": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_signs(self):
        text = self.cleaned_data["signs"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class LeafForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = LeafPhoto
        fields = ["crop", "note", "photo"]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
