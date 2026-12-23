from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Invite, Profile, ProjectIdea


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


class IdeaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProjectIdea
        fields = ["title", "topic", "summary", "skills"]
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 4}),
            "skills": forms.CheckboxSelectMultiple(),
        }

    def clean_summary(self):
        text = self.cleaned_data["summary"].strip()
        if len(text) < 40:
            raise forms.ValidationError("Please write at least 40 characters.")
        return text

    def clean_skills(self):
        skills = self.cleaned_data["skills"]
        if len(skills) > 8:
            raise forms.ValidationError("Choose 8 skills or fewer.")
        return skills


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ProfileForm(BootstrapMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(
        choices=ProjectIdea.TOPICS, widget=forms.CheckboxSelectMultiple)
    free_days = forms.MultipleChoiceField(
        choices=Profile.DAYS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Profile
        fields = ["name", "course", "about", "skills", "interests", "free_days",
                  "contact", "is_open"]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 3}),
            "skills": forms.CheckboxSelectMultiple(),
        }


class InviteForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Invite
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 7})}
