from django.contrib import admin

from .models import Article, Category, Report


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["title", "source_name", "category", "owner", "created_at"]
    list_filter = ["category"]
    search_fields = ["title", "text"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["article", "owner", "rate", "source", "created_at"]
