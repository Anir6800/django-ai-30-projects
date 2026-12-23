from django.contrib import admin

from .models import Checkup, Crop, Disease, LeafPhoto


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ["name", "local_name"]
    search_fields = ["name", "local_name"]


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ["name", "crop", "main_sign", "owner"]
    list_filter = ["main_sign", "crop"]
    search_fields = ["name", "signs"]


@admin.register(LeafPhoto)
class LeafPhotoAdmin(admin.ModelAdmin):
    list_display = ["crop", "owner", "note", "uploaded_at"]


@admin.register(Checkup)
class CheckupAdmin(admin.ModelAdmin):
    list_display = ["leaf", "sign", "confidence", "advice_source", "created_at"]
    list_filter = ["sign"]
