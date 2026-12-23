from django import forms

from .models import JobDescription


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class JobForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = JobDescription
        fields = ["title", "company", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 8})}
