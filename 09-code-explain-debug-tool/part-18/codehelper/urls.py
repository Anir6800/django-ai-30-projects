from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("snippets/", views.snippet_list, name="snippet_list"),
    path("snippets/add/", views.snippet_create, name="snippet_create"),
    path("snippets/<int:pk>/", views.snippet_detail, name="snippet_detail"),
    path("snippets/<int:pk>/edit/", views.snippet_update, name="snippet_update"),
    path("snippets/<int:pk>/delete/", views.snippet_delete, name="snippet_delete"),
    path("check/", views.check_snippet, name="check_snippet"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.report_list, name="report_list"),
    path("history/<int:pk>/", views.report_detail, name="report_detail"),
    path("history/<int:pk>/delete/", views.report_delete, name="report_delete"),
]
