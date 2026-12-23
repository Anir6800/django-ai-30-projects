from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("signup/", views.signup, name="signup"),
    path("ideas/", views.idea_list, name="idea_list"),
    path("ideas/add/", views.idea_create, name="idea_create"),
    path("ideas/<int:pk>/", views.idea_detail, name="idea_detail"),
    path("ideas/<int:pk>/edit/", views.idea_update, name="idea_update"),
    path("ideas/<int:pk>/delete/", views.idea_delete, name="idea_delete"),
    path("ideas/<int:pk>/matches/", views.matches, name="matches"),
    path("ideas/<int:pk>/invite/<int:profile_pk>/", views.invite, name="invite"),
    path("invites/", views.invite_list, name="invite_list"),
    path("invites/<int:pk>/answer/", views.invite_answer, name="invite_answer"),
    path("invites/<int:pk>/delete/", views.invite_delete, name="invite_delete"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
]
