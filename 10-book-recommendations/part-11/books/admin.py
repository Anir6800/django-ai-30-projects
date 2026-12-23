from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "genre", "moods", "owner"]
    list_filter = ["genre"]
    search_fields = ["title", "author", "description"]
