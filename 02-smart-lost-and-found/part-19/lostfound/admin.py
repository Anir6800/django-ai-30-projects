from django.contrib import admin

from .models import Claim, Item, Place


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "area"]
    list_filter = ["area"]
    search_fields = ["name"]


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "category", "colour", "place", "date", "owner"]
    list_filter = ["kind", "category"]
    search_fields = ["title", "description"]


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ["item", "claimant", "score", "status", "created_at"]
    list_filter = ["status"]
