from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("snippets/", views.snippet_list, name="snippet_list"),
    path("snippets/add/", views.snippet_create, name="snippet_create"),
    path("snippets/<int:pk>/", views.snippet_detail, name="snippet_detail"),
]
