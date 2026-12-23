from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("phrases/", views.phrase_list, name="phrase_list"),
    path("phrases/add/", views.phrase_create, name="phrase_create"),
    path("phrases/<int:pk>/", views.phrase_detail, name="phrase_detail"),
]
