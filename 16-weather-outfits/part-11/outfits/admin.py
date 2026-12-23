from django.contrib import admin

from .models import ClothingItem


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "colour", "warmth", "owner"]
    list_filter = ["kind", "rain_safe"]
    search_fields = ["name"]
