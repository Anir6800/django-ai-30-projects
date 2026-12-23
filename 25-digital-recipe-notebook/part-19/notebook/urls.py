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
    path("recipes/<int:pk>/ingredients/", views.recipe_ingredients, name="recipe_ingredients"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("plan/", views.plan, name="plan"),
    path("plan/idea/", views.plan_idea, name="plan_idea"),
    path("plan/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
    path("shopping/", views.shopping_list, name="shopping_list"),
    path("shopping/save/", views.shopping_save, name="shopping_save"),
    path("shopping/<int:pk>/", views.shopping_detail, name="shopping_detail"),
    path("shopping/<int:pk>/delete/", views.shopping_delete, name="shopping_delete"),
]
