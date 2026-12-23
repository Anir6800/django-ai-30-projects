from django.contrib import admin

from .models import Draft


@admin.register(Draft)
class DraftAdmin(admin.ModelAdmin):
    list_display = ["title", "text", "created_at", "owner"]
    search_fields = ["title", "text"]
