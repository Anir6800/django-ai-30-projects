from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Exercise


class BootstrapMixin:
    """Adds CSS classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxSelectMultiple, forms.RadioSelect)):
                css = "choice-list"
            elif isinstance(widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            elif isinstance(widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = css


class ExerciseForm(BootstrapMixin, forms.ModelForm):
    avoid_for = forms.MultipleChoiceField(
        label="Leave out when this is sore", choices=Exercise.LIMITS, required=False,
        widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Exercise
        fields = [
            "name", "muscle", "level", "equipment",
            "minutes", "low_impact", "avoid_for", "how_to",
        ]
        widgets = {"how_to": forms.Textarea(attrs={"rows": 3})}

    def clean_minutes(self):
        minutes = self.cleaned_data["minutes"]
        if not 1 <= minutes <= 10:
            raise forms.ValidationError("Use 1 to 10 minutes, so it fits into a plan.")
        return minutes

    def clean_how_to(self):
        text = self.cleaned_data["how_to"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please explain it in at least 20 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
