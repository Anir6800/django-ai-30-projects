from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CATEGORIES, MAX_AMOUNT, Expense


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


class CsvForm(BootstrapMixin, forms.Form):
    file = forms.FileField(
        label="CSV file", help_text="Columns: date, category, note, amount. At most 1 MB."
    )

    def clean_file(self):
        file = self.cleaned_data["file"]
        if not file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please choose a .csv file.")
        if file.size > 1024 * 1024:
            raise forms.ValidationError("The file is too big. The limit is 1 MB.")
        return file


class MonthForm(BootstrapMixin, forms.Form):
    """Shows only months in which the user has expenses."""
    month = forms.ChoiceField()

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        months = user.expenses.dates("date", "month", order="DESC")
        self.fields["month"].choices = [(f"{m:%Y-%m}", f"{m:%B %Y}") for m in months]

    def clean_month(self):
        return date.fromisoformat(self.cleaned_data["month"] + "-01")


class BudgetForm(BootstrapMixin, forms.Form):
    """One field for each category. An empty field means no budget."""

    def __init__(self, *args, user, **kwargs):
        self.user = user
        saved = {budget.category: budget.amount for budget in user.budgets.all()}
        super().__init__(*args, initial=saved, **kwargs)
        for code, name in CATEGORIES:
            self.fields[code] = forms.DecimalField(
                label=f"{name} (rupees in a month)", required=False,
                min_value=1, max_value=MAX_AMOUNT, decimal_places=2,
            )
            self.fields[code].widget.attrs["class"] = "form-control"

    def save(self):
        for code, amount in self.cleaned_data.items():
            if amount:
                self.user.budgets.update_or_create(category=code, defaults={"amount": amount})
            else:
                self.user.budgets.filter(category=code).delete()
