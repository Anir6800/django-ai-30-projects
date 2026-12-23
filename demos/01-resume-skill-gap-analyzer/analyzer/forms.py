from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import JobDescription, Resume
from .services.resume_reader import ResumeError, read_resume

MAX_UPLOAD_SIZE = 2 * 1024 * 1024  # 2 MB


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

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 50:
            raise forms.ValidationError("Please write at least 50 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ResumeForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Resume
        fields = ["title", "file"]

    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError("The file is bigger than 2 MB.")
        try:
            self.instance.text = read_resume(file)
        except ResumeError as error:
            raise forms.ValidationError(str(error))
        return file


class AnalyzeForm(BootstrapMixin, forms.Form):
    resume = forms.ModelChoiceField(queryset=Resume.objects.none())
    job = forms.ModelChoiceField(queryset=JobDescription.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resume"].queryset = user.resumes.all()
        self.fields["job"].queryset = JobDescription.objects.visible_to(user)
