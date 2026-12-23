from django.contrib import admin

from .models import Area, Provider


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "area", "rate", "experience"]
    list_filter = ["category", "area"]
    search_fields = ["name", "about"]
