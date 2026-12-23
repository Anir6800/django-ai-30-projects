from django.contrib import admin

from .models import ExchangeRequest, Profile, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "owner", "is_approved", "created_at"]
    list_editable = ["is_approved"]
    list_filter = ["is_approved", "category"]
    search_fields = ["name", "description"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["name", "is_open"]
    list_filter = ["is_open"]


@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):
    """Chat messages are private, so they are not shown in the admin."""
    list_display = ["sender", "receiver", "score", "status", "created_at"]
    list_filter = ["status"]
