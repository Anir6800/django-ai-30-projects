from django.contrib import admin

from .models import Booking, HourRecord, ParkingArea, Slot


@admin.register(ParkingArea)
class ParkingAreaAdmin(admin.ModelAdmin):
    list_display = ["name", "address", "price_per_hour", "car_slots", "bike_slots", "owner"]
    search_fields = ["name", "address"]


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ["name", "area", "vehicle"]
    list_filter = ["vehicle", "area"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["slot", "start", "end", "vehicle_number", "user", "cancelled"]
    list_filter = ["slot__area"]


@admin.register(HourRecord)
class HourRecordAdmin(admin.ModelAdmin):
    list_display = ["area", "date", "hour", "percent"]
    list_filter = ["area"]
