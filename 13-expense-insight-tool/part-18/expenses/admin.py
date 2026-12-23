from django.contrib import admin

from .models import Budget, Expense, Report


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["note", "category", "amount", "date", "owner"]
    list_filter = ["category"]
    search_fields = ["note"]


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ["owner", "category", "amount"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["month", "owner", "source", "created_at"]
