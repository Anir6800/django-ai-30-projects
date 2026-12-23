from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("movies/", views.movie_list, name="movie_list"),
    path("movies/add/", views.movie_create, name="movie_create"),
    path("movies/<int:pk>/", views.movie_detail, name="movie_detail"),
]
