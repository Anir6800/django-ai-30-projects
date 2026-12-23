from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_create, name="product_create"),
    path("products/mine/", views.my_products, name="my_products"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("products/<int:pk>/edit/", views.product_update, name="product_update"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("products/<int:pk>/photos/", views.product_photos, name="product_photos"),
    path("products/<int:pk>/describe/", views.product_describe, name="product_describe"),
    path("products/<int:pk>/compare/", views.compare_change, name="compare_change"),
    path("products/<int:pk>/offer/", views.offer_create, name="offer_create"),
    path("offers/", views.offer_list, name="offer_list"),
    path("offers/<int:pk>/", views.offer_detail, name="offer_detail"),
    path("offers/<int:pk>/answer/", views.offer_answer, name="offer_answer"),
    path("offers/<int:pk>/pay/", views.offer_pay, name="offer_pay"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("compare/", views.compare, name="compare"),
    path("photos/<int:pk>/", views.photo_file, name="photo_file"),
    path("photos/<int:pk>/delete/", views.photo_delete, name="photo_delete"),
]
