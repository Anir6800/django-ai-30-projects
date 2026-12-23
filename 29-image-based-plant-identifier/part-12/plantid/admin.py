from django.contrib import admin

from .models import LeafPhoto, Plant, PlantType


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
