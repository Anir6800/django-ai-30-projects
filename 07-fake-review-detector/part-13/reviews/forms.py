from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Review
from .services.csv_reader import CsvError, read_reviews

MAX_UPLOAD_SIZE = 1024 * 1024  # 1 MB


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ["product", "rating", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 6})}

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return text


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ImportForm(BootstrapMixin, forms.Form):
    file = forms.FileField(
        label="CSV file", help_text="Columns: product, rating, text. Up to 200 reviews and 1 MB.")

    def clean_file(self):
        file = self.cleaned_data["file"]
        if not file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please choose a CSV file.")
        if file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError("The file is bigger than 1 MB.")
        try:
            self.rows = read_reviews(file)
        except CsvError as error:
            raise forms.ValidationError(str(error))
        return file


class CheckForm(BootstrapMixin, forms.Form):
    review = forms.ModelChoiceField(queryset=Review.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["review"].queryset = Review.objects.visible_to(user)
