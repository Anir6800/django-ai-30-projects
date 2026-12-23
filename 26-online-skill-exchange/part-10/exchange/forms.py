from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Skill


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


class SkillForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Skill
        fields = ["name", "category", "description", "first_session"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        same = Skill.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
        if same.exists():
            raise forms.ValidationError("This skill is already in the list.")
        return name

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
