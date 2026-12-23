from django.contrib import admin

from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["note", "category", "amount", "date", "owner"]
    list_filter = ["category"]
    search_fields = ["note"]
