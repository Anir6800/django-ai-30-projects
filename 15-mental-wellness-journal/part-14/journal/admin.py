from django.contrib import admin

from .models import Activity, Entry


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["title", "minutes", "lowest_mood", "highest_mood"]
    search_fields = ["title", "steps"]


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["date", "mood"]
    list_filter = ["mood"]

    def get_queryset(self, request):
        """Staff must not read private journals, so only samples are listed."""
        return super().get_queryset(request).filter(owner=None)
