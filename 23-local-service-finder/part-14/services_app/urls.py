from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("nearby/", views.nearby, name="nearby"),
    path("providers/", views.provider_list, name="provider_list"),
    path("providers/add/", views.provider_create, name="provider_create"),
    path("providers/<int:pk>/", views.provider_detail, name="provider_detail"),
    path("providers/<int:pk>/edit/", views.provider_update, name="provider_update"),
    path("providers/<int:pk>/delete/", views.provider_delete, name="provider_delete"),
    path("providers/<int:pk>/book/", views.booking_create, name="booking_create"),
]
