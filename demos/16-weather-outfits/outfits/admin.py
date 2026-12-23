from django.contrib import admin

from .models import City, ClothingItem, Plan


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "colour", "warmth", "owner"]
    list_filter = ["kind", "rain_safe"]
    search_fields = ["name"]


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ["name", "state", "sample_temperature", "sample_rain"]


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["owner", "city", "occasion", "tip_source", "created_at"]
