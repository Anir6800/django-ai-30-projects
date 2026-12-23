from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import MAX_AMOUNT, Expense


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class ExpenseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["note", "category", "amount", "date"]
        widgets = {"date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if not 0 < amount <= MAX_AMOUNT:
            raise forms.ValidationError(f"Please enter 0.01 to {MAX_AMOUNT} rupees.")
        return amount


class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
