from django.contrib import admin

from .models import Lecture, NoteSet, QuizResult, Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Lecture)
class LectureAdmin(admin.ModelAdmin):
    list_display = ["title", "subject", "owner", "created_at"]
    list_filter = ["subject"]
    search_fields = ["title", "transcript"]


@admin.register(NoteSet)
class NoteSetAdmin(admin.ModelAdmin):
    list_display = ["lecture", "owner", "source", "created_at"]


@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ["notes", "score", "created_at"]
