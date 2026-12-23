from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("phrases/", views.phrase_list, name="phrase_list"),
    path("phrases/add/", views.phrase_create, name="phrase_create"),
    path("phrases/<int:pk>/", views.phrase_detail, name="phrase_detail"),
    path("phrases/<int:pk>/edit/", views.phrase_update, name="phrase_update"),
    path("phrases/<int:pk>/delete/", views.phrase_delete, name="phrase_delete"),
    path("phrases/<int:pk>/practice/", views.phrase_practice, name="phrase_practice"),
    path("history/", views.attempt_list, name="attempt_list"),
    path("history/<int:pk>/", views.attempt_detail, name="attempt_detail"),
    path("history/<int:pk>/delete/", views.attempt_delete, name="attempt_delete"),
]
