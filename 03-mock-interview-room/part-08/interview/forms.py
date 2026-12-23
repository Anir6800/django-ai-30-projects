from django import forms

from .models import Question


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class QuestionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Question
        fields = ["role", "level", "text", "key_points"]
        widgets = {"text": forms.Textarea(attrs={"rows": 3}),
                   "key_points": forms.Textarea(attrs={"rows": 3})}
