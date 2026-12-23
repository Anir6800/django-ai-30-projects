from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q

from .models import Exercise, Profile, WorkoutLog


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


class ProfileForm(BootstrapMixin, forms.ModelForm):
    days = forms.IntegerField(
        label="Days per week", min_value=2, max_value=6, initial=3,
        help_text="2 to 6. There is always at least one rest day.")
    minutes = forms.IntegerField(
        label="Minutes per day", min_value=10, max_value=45, initial=20,
        help_text="10 to 45, with warm-up and cool-down. Short is fine.")
    equipment = forms.MultipleChoiceField(
        label="I have", choices=Exercise.EQUIPMENT[1:], required=False,
        widget=forms.CheckboxSelectMultiple)
    limits = forms.MultipleChoiceField(
        label="Sore or weak areas", choices=Exercise.LIMITS, required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Exercises that use this area a lot are left out. Only you can see this.")
    is_ready = forms.BooleanField(
        label="I feel well enough to exercise, or a doctor said it is okay",
        error_messages={"required": "Please talk to a doctor first."})

    class Meta:
        model = Profile
        fields = ["goal", "level", "days", "minutes", "equipment", "limits", "low_impact"]
        labels = {"low_impact": "Only low-impact exercises, no jumping"}


class LogForm(forms.Form):
    day = forms.IntegerField(min_value=0, max_value=6)
    effort = forms.TypedChoiceField(choices=WorkoutLog.EFFORTS, coerce=int)


class FilterForm(BootstrapMixin, forms.Form):
    """All fields are optional, so an empty form shows every exercise."""
    q = forms.CharField(label="Search", max_length=60, required=False)
    muscle = forms.ChoiceField(
        label="Area", choices=[("", "All areas")] + Exercise.MUSCLES, required=False)
    equipment = forms.ChoiceField(
        choices=[("", "Any equipment")] + Exercise.EQUIPMENT, required=False)
    sore = forms.ChoiceField(
        label="Leave out for a sore", choices=[("", "Nothing sore")] + Exercise.LIMITS, required=False)

    def apply(self, exercises):
        data = self.cleaned_data if self.is_valid() else {}
        if data.get("q"):
            exercises = exercises.filter(
                Q(name__icontains=data["q"]) | Q(how_to__icontains=data["q"]))
        for field in ["muscle", "equipment"]:
            if data.get(field):
                exercises = exercises.filter(**{field: data[field]})
        if data.get("sore"):
            exercises = [e for e in exercises if data["sore"] not in e.avoid_for]
        return exercises
