from django.contrib import admin

from .models import EmailTemplate, Reply


@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "intent", "created_at", "owner"]
    list_filter = ["intent"]
    search_fields = ["name", "body"]


@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ["id", "owner", "intent", "source", "created_at"]
