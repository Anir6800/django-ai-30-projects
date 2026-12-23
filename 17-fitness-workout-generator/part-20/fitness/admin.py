from django.contrib import admin

from .models import Exercise


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ["name", "muscle", "level", "equipment", "low_impact", "owner"]
    list_filter = ["muscle", "level", "equipment", "low_impact"]
    search_fields = ["name", "how_to"]
