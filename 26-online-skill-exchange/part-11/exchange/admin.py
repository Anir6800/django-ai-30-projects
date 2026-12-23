from django.contrib import admin

from .models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "owner", "is_approved", "created_at"]
    list_editable = ["is_approved"]
    list_filter = ["is_approved", "category"]
    search_fields = ["name", "description"]
