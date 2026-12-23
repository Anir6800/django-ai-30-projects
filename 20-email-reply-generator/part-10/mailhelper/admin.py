from django.contrib import admin

from .models import EmailTemplate


@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "intent", "created_at"]
    list_filter = ["intent"]
    search_fields = ["name", "body"]
