from django.contrib import admin

from .models import CareLog, Pet, Reminder


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ["name", "species", "breed", "age", "weight", "owner"]
    list_filter = ["species"]
    search_fields = ["name", "breed"]


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ["title", "pet", "kind", "due_at", "repeat"]
    list_filter = ["kind", "repeat"]


@admin.register(CareLog)
class CareLogAdmin(admin.ModelAdmin):
    list_display = ["title", "pet", "kind", "done_at"]
    list_filter = ["kind"]
