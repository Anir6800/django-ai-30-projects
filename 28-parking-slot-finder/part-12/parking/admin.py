from django.contrib import admin

from .models import ParkingArea, Slot


@admin.register(ParkingArea)
class ParkingAreaAdmin(admin.ModelAdmin):
    list_display = ["name", "address", "price_per_hour", "car_slots", "bike_slots", "owner"]
    search_fields = ["name", "address"]


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ["name", "area", "vehicle"]
    list_filter = ["vehicle", "area"]
