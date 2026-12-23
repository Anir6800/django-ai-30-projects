import re

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import EmailTemplate, ReceivedEmail, Reply

# These words can stand in { } inside a template. The app fills them.
PLACEHOLDERS = {"name", "topic", "points"}
MAX_CHARS, MAX_POINTS = 5000, 5


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class TemplateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = EmailTemplate
        fields = ["name", "intent", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 8})}
        help_texts = {
            "body": "Write {points} where your answer should go. You can also use {name} and {topic}.",
        }

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        names = set(re.findall(r"\{(\w+)\}", body))
        if "points" not in names:
            raise forms.ValidationError("Write {points} where your own answer should go.")
        if names - PLACEHOLDERS:
            raise forms.ValidationError("Use only {name}, {topic} and {points}.")
        return body


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ReceivedEmailForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ReceivedEmail
        fields = ["sender_name", "subject", "body", "key_points", "tone", "length"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 6}),
            "key_points": forms.Textarea(attrs={"rows": 3, "placeholder": "I can come at 11 am"}),
        }
        help_texts = {"sender_name": "This name goes into the greeting, for example Ms. Joshi."}

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if len(body) > MAX_CHARS:
            raise forms.ValidationError(f"Please keep the email under {MAX_CHARS} characters.")
        return body

    def clean_key_points(self):
        lines = [line.strip(" -\t") for line in self.cleaned_data["key_points"].splitlines()]
        lines = [line for line in lines if line]
        if not 1 <= len(lines) <= MAX_POINTS:
            raise forms.ValidationError(f"Please write 1 to {MAX_POINTS} points.")
        return "\n".join(lines)


class ReplyForm(BootstrapMixin, forms.Form):
    email = forms.ModelChoiceField(queryset=ReceivedEmail.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].queryset = user.received_emails.all()


class EditReplyForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reply
        fields = ["subject", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 12})}
