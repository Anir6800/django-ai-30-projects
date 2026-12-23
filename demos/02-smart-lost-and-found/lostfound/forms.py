from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Claim, Item, Message
from .services.photos import PhotoError, fingerprint, make_copy, open_photo


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Item
        fields = ["kind", "title", "category", "colour", "place", "date", "description", "contact", "photo"]
        labels = {"kind": "Did you lose it or find it?"}
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 4}),
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
        }

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("The date cannot be in the future.")
        return date

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text

    def clean_photo(self):
        file = self.cleaned_data["photo"]
        if "photo" not in self.changed_data or not file:
            return file  # no new photo was chosen
        try:
            photo = open_photo(file)
        except PhotoError as error:
            raise forms.ValidationError(str(error))
        self.instance.photo_hash = fingerprint(photo)
        return make_copy(photo)


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class ClaimForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Claim
        fields = ["message"]
        labels = {"message": "How can you show that this is the right item?"}
        help_texts = {"message": "Write a detail that is not in the photo or description."}
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class MessageForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        labels = {"text": "Your message"}
