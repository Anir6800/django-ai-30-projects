from django.contrib import admin

from .models import Draft, Rewrite


@admin.register(Draft)
class DraftAdmin(admin.ModelAdmin):
    list_display = ["title", "text", "created_at", "owner"]
    search_fields = ["title", "text"]


@admin.register(Rewrite)
class RewriteAdmin(admin.ModelAdmin):
    list_display = ["draft", "owner", "tone", "source", "created_at"]
