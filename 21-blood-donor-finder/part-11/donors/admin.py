from django.contrib import admin

from .models import Area, Donor


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ["short_name", "blood_group", "area", "owner", "last_donation", "available"]
    list_filter = ["blood_group", "available", "area"]
    search_fields = ["name"]
