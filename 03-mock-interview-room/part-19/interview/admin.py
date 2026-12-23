from django.contrib import admin

from .models import Interview, Question, Role


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "role", "level", "owner", "created_at"]
    list_filter = ["role", "level"]
    search_fields = ["text", "key_points"]


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ["role", "owner", "score", "feedback_source", "created_at"]
