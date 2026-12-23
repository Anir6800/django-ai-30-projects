from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("plants/", views.plant_list, name="plant_list"),
    path("plants/add/", views.plant_create, name="plant_create"),
    path("plants/<int:pk>/", views.plant_detail, name="plant_detail"),
    path("plants/<int:pk>/edit/", views.plant_update, name="plant_update"),
    path("plants/<int:pk>/delete/", views.plant_delete, name="plant_delete"),
]
