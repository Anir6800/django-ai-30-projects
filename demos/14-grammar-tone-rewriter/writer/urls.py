from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("drafts/", views.draft_list, name="draft_list"),
    path("drafts/add/", views.draft_create, name="draft_create"),
    path("drafts/<int:pk>/", views.draft_detail, name="draft_detail"),
    path("drafts/<int:pk>/edit/", views.draft_update, name="draft_update"),
    path("drafts/<int:pk>/delete/", views.draft_delete, name="draft_delete"),
    path("rewrite/", views.rewrite_draft, name="rewrite_draft"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.rewrite_list, name="rewrite_list"),
    path("history/<int:pk>/", views.rewrite_detail, name="rewrite_detail"),
    path("history/<int:pk>/delete/", views.rewrite_delete, name="rewrite_delete"),
]
