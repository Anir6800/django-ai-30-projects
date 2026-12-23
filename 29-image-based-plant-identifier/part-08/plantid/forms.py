from django import forms

from .models import Plant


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
