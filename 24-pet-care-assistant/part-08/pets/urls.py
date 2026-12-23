from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("pets/", views.pet_list, name="pet_list"),
    path("pets/add/", views.pet_create, name="pet_create"),
    path("pets/<int:pk>/", views.pet_detail, name="pet_detail"),
]
