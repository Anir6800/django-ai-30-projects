from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import LeafPhoto, Plant
from .services.photos import PhotoError, make_copy, open_photo


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class PlantForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Plant
        fields = ["name", "local_name", "plant_type", "leaf_shape", "leaf_edge",
                  "leaf_size", "leaf_smell", "leaf_colour", "care"]
        widgets = {"care": forms.Textarea(attrs={"rows": 3})}

    def clean_care(self):
        text = self.cleaned_data["care"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class AnswerForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = LeafPhoto
        fields = ["leaf_shape", "leaf_edge", "leaf_size", "leaf_smell", "note"]


class LeafForm(AnswerForm):
    """The same questions plus the photo."""

    class Meta(AnswerForm.Meta):
        fields = ["photo", *AnswerForm.Meta.fields]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
