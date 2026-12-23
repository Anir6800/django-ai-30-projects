from django.contrib import admin

from .models import Movie, WatchItem


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "genre", "moods", "minutes", "owner"]
    list_filter = ["genre", "language"]
    search_fields = ["title", "description"]


@admin.register(WatchItem)
class WatchItemAdmin(admin.ModelAdmin):
    list_display = ["movie", "owner", "status", "rating"]
