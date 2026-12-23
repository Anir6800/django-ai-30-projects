from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import ParkingArea, Vehicle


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


class AreaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ParkingArea
        fields = ["name", "address", "lat", "lng", "price_per_hour",
                  "car_slots", "bike_slots"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remember the old numbers, because a slot may already be booked by someone.
        saved = self.instance.pk
        self.old_cars = self.instance.car_slots if saved else 0
        self.old_bikes = self.instance.bike_slots if saved else 0

    def clean_price_per_hour(self):
        price = self.cleaned_data["price_per_hour"]
        if price > 500:
            raise forms.ValidationError("The price can be at most Rs 500 per hour.")
        return price

    def clean(self):
        data = super().clean()
        cars, bikes = data.get("car_slots"), data.get("bike_slots")
        if cars is None or bikes is None:
            return data
        if not 1 <= cars + bikes <= 200:
            raise forms.ValidationError("An area needs 1 to 200 slots.")
        if cars < self.old_cars or bikes < self.old_bikes:
            raise forms.ValidationError("You can add slots, but you cannot remove them.")
        return data


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass


class FindForm(BootstrapMixin, forms.Form):
    vehicle = forms.ChoiceField(choices=Vehicle.choices)
    max_km = forms.TypedChoiceField(
        label="Distance", coerce=int, choices=[(2, "2 km"), (5, "5 km"), (10, "10 km")])
    lat = forms.FloatField(label="Your latitude", min_value=-90, max_value=90)
    lng = forms.FloatField(label="Your longitude", min_value=-180, max_value=180)
