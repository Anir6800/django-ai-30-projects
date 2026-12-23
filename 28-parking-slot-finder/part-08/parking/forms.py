from django import forms

from .models import ParkingArea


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
