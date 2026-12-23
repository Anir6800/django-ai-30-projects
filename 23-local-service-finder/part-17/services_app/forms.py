from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Booking, Category, Provider, Review
from .services.booking import is_busy


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                continue
            css = "form-control"
            if isinstance(field.widget, forms.Select):
                css = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            field.widget.attrs["class"] = css


class ProviderForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Provider
        fields = ["name", "category", "area", "rate", "experience", "about", "phone"]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 3}),
            "phone": forms.TextInput(attrs={"inputmode": "numeric"}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if len(phone) != 10 or not phone.isdigit():
            raise forms.ValidationError("Please write a 10-digit phone number.")
        return phone

    def clean_rate(self):
        rate = self.cleaned_data["rate"]
        if not 50 <= rate <= 5000:
            raise forms.ValidationError("The price must be between Rs 50 and Rs 5000.")
        return rate


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class NearbyForm(BootstrapMixin, forms.Form):
    category = forms.ChoiceField(
        label="Service", required=False, choices=[("", "All services"), *Category.choices])
    max_km = forms.TypedChoiceField(
        label="Distance", coerce=int, choices=[(5, "5 km"), (10, "10 km"), (25, "25 km")])
    lat = forms.FloatField(label="Your latitude", min_value=-90, max_value=90)
    lng = forms.FloatField(label="Your longitude", min_value=-180, max_value=180)


class ProblemForm(BootstrapMixin, forms.Form):
    problem = forms.CharField(
        label="What work do you need?", min_length=10, max_length=300,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Do not write your address or phone number here.")


class BookingForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["date", "hour", "message"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, provider, **kwargs):
        super().__init__(*args, **kwargs)
        self.provider = provider

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a later date.")
        return date

    def clean(self):
        data = super().clean()
        if data.get("date") and is_busy(self.provider, data["date"], data.get("hour")):
            self.add_error("hour", "This time is already taken. Please choose another time.")
        return data


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ["stars", "comment"]
        widgets = {"stars": forms.Select(choices=[(n, f"{n} of 5") for n in (5, 4, 3, 2, 1)])}
