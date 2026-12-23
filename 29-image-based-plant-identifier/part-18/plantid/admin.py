from django.contrib import admin

from .models import Identification, LeafPhoto, Plant, PlantType


@admin.register(PlantType)
class PlantTypeAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ["name", "local_name", "plant_type", "leaf_shape", "owner"]
    list_filter = ["plant_type", "leaf_shape"]
    search_fields = ["name", "local_name"]


@admin.register(LeafPhoto)
class LeafPhotoAdmin(admin.ModelAdmin):
    list_display = ["note", "owner", "leaf_shape", "uploaded_at"]


@admin.register(Identification)
class IdentificationAdmin(admin.ModelAdmin):
    list_display = ["leaf", "confidence", "chosen_plant", "opinion_source", "created_at"]
    list_filter = ["confidence"]
