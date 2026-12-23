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
    path("dashboard/", views.dashboard, name="dashboard"),
    path("weather/", views.weather, name="weather"),
    path("wear/", views.wear, name="wear"),
    path("history/", views.plan_list, name="plan_list"),
    path("history/<int:pk>/", views.plan_detail, name="plan_detail"),
    path("history/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
]
