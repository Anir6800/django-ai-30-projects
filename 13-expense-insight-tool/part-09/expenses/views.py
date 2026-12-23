from django.contrib import messages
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
        messages.success(request, "Expense added.")
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Add an expense"}
    return render(request, "expenses/form.html", context)


def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(request.POST or None, instance=expense)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Edit expense"}
    return render(request, "expenses/form.html", context)


def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == "POST":
        expense.delete()
        messages.success(request, "Expense deleted.")
        return redirect("expense_list")
    return render(request, "expenses/confirm_delete.html", {"object": expense})
