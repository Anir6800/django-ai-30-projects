from django.contrib import admin

from .models import Category, Offer, Product, ProductPhoto


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "owner", "condition", "price", "status"]
    list_filter = ["category", "condition"]
    search_fields = ["title", "description"]


@admin.register(ProductPhoto)
class ProductPhotoAdmin(admin.ModelAdmin):
    list_display = ["product", "photo"]


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ["product", "buyer", "amount", "status", "created_at"]
    list_filter = ["status"]
