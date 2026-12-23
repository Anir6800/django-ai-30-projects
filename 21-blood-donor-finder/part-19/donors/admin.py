from django.contrib import admin

from .models import Area, ContactRequest, Donor, Need


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ["short_name", "blood_group", "area", "owner", "last_donation", "available"]
    list_filter = ["blood_group", "available", "area"]
    search_fields = ["name"]


@admin.register(Need)
class NeedAdmin(admin.ModelAdmin):
    list_display = ["blood_group", "units", "hospital", "needed_by", "owner"]


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ["donor", "need", "status", "created_at"]
    list_filter = ["status"]
