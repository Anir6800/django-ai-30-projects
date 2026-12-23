from django.contrib import admin

from .models import ProjectIdea, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category"]
    list_filter = ["category"]
    search_fields = ["name"]


@admin.register(ProjectIdea)
class ProjectIdeaAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "owner", "created_at"]
    list_filter = ["topic"]
    search_fields = ["title", "summary"]
    filter_horizontal = ["skills"]
