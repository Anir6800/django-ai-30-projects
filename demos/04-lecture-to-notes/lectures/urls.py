from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("lectures/", views.lecture_list, name="lecture_list"),
    path("lectures/add/", views.lecture_create, name="lecture_create"),
    path("lectures/upload/", views.lecture_upload, name="lecture_upload"),
    path("lectures/<int:pk>/audio/", views.lecture_audio, name="lecture_audio"),
    path("lectures/<int:pk>/notes/", views.lecture_notes, name="lecture_notes"),
    path("lectures/<int:pk>/transcribe/", views.lecture_transcribe, name="lecture_transcribe"),
    path("notes/", views.notes_list, name="notes_list"),
    path("notes/<int:pk>/", views.notes_detail, name="notes_detail"),
    path("notes/<int:pk>/delete/", views.notes_delete, name="notes_delete"),
    path("lectures/<int:pk>/", views.lecture_detail, name="lecture_detail"),
    path("lectures/<int:pk>/edit/", views.lecture_update, name="lecture_update"),
    path("lectures/<int:pk>/delete/", views.lecture_delete, name="lecture_delete"),
]
