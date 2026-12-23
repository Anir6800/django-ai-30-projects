from django.contrib import admin

from .models import JobDescription, Resume, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "aliases"]
    list_filter = ["category"]
    search_fields = ["name", "aliases"]


@admin.register(JobDescription)
class JobDescriptionAdmin(admin.ModelAdmin):
    list_display = ["title", "company", "owner", "created_at"]
    search_fields = ["title", "company", "description"]


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "uploaded_at"]
