from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("items/", views.item_list, name="item_list"),
    path("items/add/", views.item_create, name="item_create"),
    path("items/<int:pk>/", views.item_detail, name="item_detail"),
    path("items/<int:pk>/edit/", views.item_update, name="item_update"),
    path("items/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("items/<int:pk>/photo/", views.item_photo, name="item_photo"),
    path("items/<int:pk>/returned/", views.item_returned, name="item_returned"),
    path("items/<int:pk>/claim/", views.claim_create, name="claim_create"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("claims/", views.claim_list, name="claim_list"),
    path("claims/<int:pk>/", views.claim_detail, name="claim_detail"),
    path("claims/<int:pk>/answer/", views.claim_answer, name="claim_answer"),
    path("items/<int:pk>/describe/", views.item_describe, name="item_describe"),
    path("items/<int:pk>/matches/", views.item_matches, name="item_matches"),
]
