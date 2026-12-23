from django.contrib import admin

from .models import Attempt, Language, Phrase


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ["name", "code"]
    search_fields = ["name"]


@admin.register(Phrase)
class PhraseAdmin(admin.ModelAdmin):
    list_display = ["text", "language", "level", "owner", "created_at"]
    list_filter = ["language", "level"]
    search_fields = ["text", "meaning"]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ["phrase", "owner", "score", "by_voice", "tip_source", "created_at"]
