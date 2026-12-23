from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BudgetForm, CsvForm, ExpenseForm, MonthForm, SignUpForm
from .models import Expense
from .services.ai import saving_tips
from .services.csv_import import read_csv, save_rows
from .services.insights import month_insights


def home(request):
    steps = [
        {"title": "Add expenses", "text": "Type them or import a CSV file."},
        {"title": "Set a budget", "text": "A monthly limit for each category."},
        {"title": "See insights", "text": "Changes, unusual spending and tips."},
    ]
    return render(request, "expenses/home.html", {"steps": steps})


def about(request):
    return render(request, "expenses/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("expense_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "expenses/form.html", context)


def expense_list(request):
    context = {"expenses": Expense.objects.visible_to(request.user)}
    return render(request, "expenses/expense_list.html", context)


def expense_detail(request, pk):
    expense = get_object_or_404(Expense.objects.visible_to(request.user), pk=pk)
    context = {"expense": expense}
    return render(request, "expenses/expense_detail.html", context)


@login_required
def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        expense = form.save(commit=False)
        expense.owner = request.user
        expense.save()
        messages.success(request, "Expense added.")
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Add an expense"}
    return render(request, "expenses/form.html", context)


@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk, owner=request.user)
    form = ExpenseForm(request.POST or None, instance=expense)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Edit expense"}
    return render(request, "expenses/form.html", context)


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, owner=request.user)
    if request.method == "POST":
        expense.delete()
        messages.success(request, "Expense deleted.")
        return redirect("expense_list")
    return render(request, "expenses/confirm_delete.html", {"object": expense})


@login_required
def import_csv(request):
    form = CsvForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            rows, problems = read_csv(form.cleaned_data["file"].read())
        except ValueError as error:
            form.add_error("file", str(error))
        else:
            saved = save_rows(request.user, rows)
            messages.success(request, f"{saved} new expenses, {len(rows) - saved} already saved.")
            for problem in problems[:5]:
                messages.warning(request, problem)
            return redirect("expense_list")
    context = {"form": form, "heading": "Import expenses", "button": "Import"}
    return render(request, "expenses/form.html", context)


@login_required
def budgets(request):
    form = BudgetForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budgets saved.")
        return redirect("insights")
    context = {"form": form, "heading": "My monthly budgets"}
    return render(request, "expenses/form.html", context)


@login_required
def insights(request):
    form = MonthForm(request.POST or request.GET or None, user=request.user)
    context = {"form": form}
    if form.is_valid():
        result = {"data": month_insights(request.user, form.cleaned_data["month"])}
        if request.method == "POST":
            result["tips"], result["source"] = saving_tips(result["data"])
        context["result"] = result
    return render(request, "expenses/insights.html", context)
