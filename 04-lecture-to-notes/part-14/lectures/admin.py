from django.contrib import admin

from .models import Lecture, Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Lecture)
class LectureAdmin(admin.ModelAdmin):
    list_display = ["title", "subject", "owner", "created_at"]
    list_filter = ["subject"]
    search_fields = ["title", "transcript"]
