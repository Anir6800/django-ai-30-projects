from django import forms

from .models import Disease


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
