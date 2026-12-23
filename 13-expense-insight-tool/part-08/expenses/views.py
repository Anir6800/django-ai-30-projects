from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm
from .models import Expense


def home(request):
    steps = [
        {"title": "Add expenses", "text": "Type them or import a CSV file."},
        {"title": "Set a budget", "text": "A monthly limit for each category."},
        {"title": "See insights", "text": "Changes, unusual spending and tips."},
    ]
    return render(request, "expenses/home.html", {"steps": steps})


def about(request):
    return render(request, "expenses/about.html")


def expense_list(request):
    context = {"expenses": Expense.objects.all()}
    return render(request, "expenses/expense_list.html", context)


def expense_detail(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    context = {"expense": expense}
    return render(request, "expenses/expense_detail.html", context)


def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        expense = form.save()
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Add an expense"}
    return render(request, "expenses/form.html", context)
