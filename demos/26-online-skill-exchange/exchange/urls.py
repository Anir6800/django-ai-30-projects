from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("signup/", views.signup, name="signup"),
    path("skills/", views.skill_list, name="skill_list"),
    path("skills/add/", views.skill_create, name="skill_create"),
    path("skills/<int:pk>/", views.skill_detail, name="skill_detail"),
    path("skills/<int:pk>/edit/", views.skill_update, name="skill_update"),
    path("skills/<int:pk>/delete/", views.skill_delete, name="skill_delete"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("matches/", views.match_list, name="match_list"),
    path("matches/<int:pk>/request/", views.request_create, name="request_create"),
    path("requests/", views.request_list, name="request_list"),
    path("requests/<int:pk>/", views.request_detail, name="request_detail"),
    path("requests/<int:pk>/status/", views.request_status, name="request_status"),
    path("requests/<int:pk>/messages/", views.new_messages, name="new_messages"),
]
