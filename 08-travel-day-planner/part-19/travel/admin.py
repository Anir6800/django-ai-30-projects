from django.contrib import admin

from .models import Place, Plan, Trip


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "interest", "ticket", "owner"]
    list_filter = ["city", "interest"]
    search_fields = ["name", "city"]


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["city", "date", "budget", "owner"]


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["trip", "total_cost", "total_km", "tips_source", "created_at"]
