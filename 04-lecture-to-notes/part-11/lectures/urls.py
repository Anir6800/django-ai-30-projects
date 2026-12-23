from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("lectures/", views.lecture_list, name="lecture_list"),
    path("lectures/add/", views.lecture_create, name="lecture_create"),
    path("lectures/<int:pk>/", views.lecture_detail, name="lecture_detail"),
    path("lectures/<int:pk>/edit/", views.lecture_update, name="lecture_update"),
    path("lectures/<int:pk>/delete/", views.lecture_delete, name="lecture_delete"),
]
