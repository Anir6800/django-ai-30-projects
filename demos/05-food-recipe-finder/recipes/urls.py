from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("recipes/", views.recipe_list, name="recipe_list"),
    path("recipes/add/", views.recipe_create, name="recipe_create"),
    path("recipes/<int:pk>/", views.recipe_detail, name="recipe_detail"),
    path("recipes/<int:pk>/edit/", views.recipe_update, name="recipe_update"),
    path("recipes/<int:pk>/delete/", views.recipe_delete, name="recipe_delete"),
    path("kitchen/", views.kitchen, name="kitchen"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("find/", views.find, name="find"),
    path("history/", views.search_list, name="search_list"),
    path("history/<int:pk>/", views.search_detail, name="search_detail"),
    path("history/<int:pk>/delete/", views.search_delete, name="search_delete"),
]
