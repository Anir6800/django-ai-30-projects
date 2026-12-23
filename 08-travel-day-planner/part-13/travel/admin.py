from django.contrib import admin

from .models import Place, Trip


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "interest", "ticket", "owner"]
    list_filter = ["city", "interest"]
    search_fields = ["name", "city"]


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["city", "date", "budget", "owner"]
