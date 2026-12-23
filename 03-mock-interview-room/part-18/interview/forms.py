from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Answer, Question, Role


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

    def clean_key_points(self):
        points = [p.strip() for p in self.cleaned_data["key_points"].split(",") if p.strip()]
        if len(points) < 2:
            raise forms.ValidationError("Please write at least 2 key points with commas.")
        return ", ".join(points)


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class StartForm(BootstrapMixin, forms.Form):
    role = forms.ModelChoiceField(queryset=Role.objects.all())
    level = forms.ChoiceField(choices=[("", "Any level")] + Question.LEVELS, required=False)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        data = super().clean()
        questions = Question.objects.visible_to(self.user).filter(role=data.get("role"))
        if data.get("level"):
            questions = questions.filter(level=data["level"])
        if data.get("role") and not questions.exists():
            raise forms.ValidationError("No questions found. Please choose another level.")
        data["questions"] = questions
        return data


class AnswerForm(BootstrapMixin, forms.ModelForm):
    text = forms.CharField(
        label="Your answer", required=False, max_length=3000,
        widget=forms.Textarea(attrs={"rows": 7}),
        help_text="Leave it empty to skip this question.",
    )

    class Meta:
        model = Answer
        fields = ["text", "by_voice"]
        widgets = {"by_voice": forms.HiddenInput()}
