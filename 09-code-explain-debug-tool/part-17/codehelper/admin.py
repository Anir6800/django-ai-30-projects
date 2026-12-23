from django.contrib import admin

from .models import Report, Snippet


@admin.register(Snippet)
class SnippetAdmin(admin.ModelAdmin):
    list_display = ["title", "goal", "created_at", "owner"]
    search_fields = ["title", "code"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["snippet", "owner", "score", "source", "created_at"]
