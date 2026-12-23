from django.contrib import admin

from .models import Snippet


@admin.register(Snippet)
class SnippetAdmin(admin.ModelAdmin):
    list_display = ["title", "goal", "created_at", "owner"]
    search_fields = ["title", "code"]
