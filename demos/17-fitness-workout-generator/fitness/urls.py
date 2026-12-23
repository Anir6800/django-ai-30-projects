from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("exercises/", views.exercise_list, name="exercise_list"),
    path("exercises/add/", views.exercise_create, name="exercise_create"),
    path("exercises/<int:pk>/", views.exercise_detail, name="exercise_detail"),
    path("exercises/<int:pk>/edit/", views.exercise_update, name="exercise_update"),
    path("exercises/<int:pk>/delete/", views.exercise_delete, name="exercise_delete"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("planner/", views.planner, name="planner"),
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/<int:pk>/", views.plan_detail, name="plan_detail"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
    path("plans/<int:pk>/log/", views.log_save, name="log_save"),
    path("logs/<int:pk>/delete/", views.log_delete, name="log_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
