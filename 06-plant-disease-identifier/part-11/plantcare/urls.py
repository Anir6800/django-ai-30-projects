from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("diseases/", views.disease_list, name="disease_list"),
    path("diseases/add/", views.disease_create, name="disease_create"),
    path("diseases/<int:pk>/", views.disease_detail, name="disease_detail"),
    path("diseases/<int:pk>/edit/", views.disease_update, name="disease_update"),
    path("diseases/<int:pk>/delete/", views.disease_delete, name="disease_delete"),
]
