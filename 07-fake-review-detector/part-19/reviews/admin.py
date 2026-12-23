from django.contrib import admin

from .models import Check, Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["product", "rating", "text", "created_at", "owner"]
    list_filter = ["rating"]
    search_fields = ["product", "text"]


@admin.register(Check)
class CheckAdmin(admin.ModelAdmin):
    list_display = ["review", "owner", "score", "opinion_source", "created_at"]
