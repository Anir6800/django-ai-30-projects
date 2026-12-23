from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BudgetForm, CsvForm, ExpenseForm, MonthForm, SignUpForm
from .models import Expense, Report
from .services.csv_import import read_csv, save_rows
from .services.insights import month_insights
from .services.reports import run_report
from .services.stats import dashboard_stats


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
    expenses = Expense.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        expenses = expenses.filter(
            Q(note__icontains=query) | Q(category__icontains=query)
        )
    page = Paginator(expenses, 10).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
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
        month = form.cleaned_data["month"]
        if request.method == "POST":
            report = run_report(request.user, month)
            return redirect("report_detail", pk=report.pk)
        context["result"] = {"data": month_insights(request.user, month)}
    return render(request, "expenses/insights.html", context)


@login_required
def report_list(request):
    reports = request.user.reports.all()
    budget = request.GET.get("budget", "")
    if budget in ("over", "ok"):
        reports = reports.filter(data__over_budget=(budget == "over"))
    page = Paginator(reports, 10).get_page(request.GET.get("page"))
    context = {"page": page, "budget": budget}
    return render(request, "expenses/report_list.html", context)


@login_required
def report_detail(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    return render(request, "expenses/report_detail.html", {"result": report})


@login_required
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    if request.method == "POST":
        report.delete()
        messages.success(request, "Report deleted.")
        return redirect("report_list")
    return render(request, "expenses/confirm_delete.html", {"object": report})


@login_required
def dashboard(request):
    return render(request, "expenses/dashboard.html", {"stats": dashboard_stats(request.user)})
