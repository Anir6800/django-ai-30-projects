from django.contrib import admin

from .models import Area, Provider, Review


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "lat", "lng"]
    list_filter = ["city"]


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "area", "rate", "owner"]
    list_filter = ["category", "area"]
    search_fields = ["name", "about"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["provider", "stars", "comment", "is_sample"]
    list_filter = ["stars", "is_sample"]
