from django.contrib import admin

from .models import Movie


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "genre", "moods", "language", "minutes"]
    list_filter = ["genre", "language"]
    search_fields = ["title", "description"]
