from django.contrib import admin

from .models import Crop, Disease


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ["name", "local_name"]
    search_fields = ["name", "local_name"]


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ["name", "crop", "main_sign", "owner"]
    list_filter = ["main_sign", "crop"]
    search_fields = ["name", "signs"]
