from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("lectures/", views.lecture_list, name="lecture_list"),
    path("lectures/<int:pk>/", views.lecture_detail, name="lecture_detail"),
]
