from django.contrib import admin

from .models import Category, Document, Summary


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "owner", "created_at"]
    list_filter = ["category"]
    search_fields = ["title", "text"]


@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ["document", "owner", "length", "source", "created_at"]
