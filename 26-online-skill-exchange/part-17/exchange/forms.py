from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Message, Profile, Skill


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


class ProfileForm(BootstrapMixin, forms.ModelForm):
    free_times = forms.MultipleChoiceField(
        choices=Profile.TIMES, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Profile
        fields = ["name", "about", "teaches", "learns", "free_times", "is_open"]
        widgets = {
            "about": forms.Textarea(attrs={
                "rows": 2, "placeholder": "Please do not write your phone number or address"}),
            "teaches": forms.CheckboxSelectMultiple(),
            "learns": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ["teaches", "learns"]:
            self.fields[name].queryset = Skill.objects.filter(is_approved=True)

    def clean(self):
        data = super().clean()
        both = set(data.get("teaches", [])) & set(data.get("learns", []))
        if both:
            names = ", ".join(sorted(skill.name for skill in both))
            raise forms.ValidationError(f"You cannot teach and learn the same: {names}.")
        return data


class MessageForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        labels = {"text": "Message"}
        widgets = {"text": forms.Textarea(attrs={"rows": 3})}
