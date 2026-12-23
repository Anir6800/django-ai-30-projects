from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["product", "rating", "text", "created_at", "owner"]
    list_filter = ["rating"]
    search_fields = ["product", "text"]
