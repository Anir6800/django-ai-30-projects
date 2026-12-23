from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Document
from .services.reader import ReadError, read_document


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class DocumentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "category", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 10})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class UploadForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "category", "file"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["file"].required = True

    def clean_file(self):
        file = self.cleaned_data["file"]
        try:
            self.instance.text = read_document(file)
        except ReadError as error:
            raise forms.ValidationError(str(error))
        return file
