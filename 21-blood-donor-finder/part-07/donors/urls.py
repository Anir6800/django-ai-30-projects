from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("donors/", views.donor_list, name="donor_list"),
    path("donors/<int:pk>/", views.donor_detail, name="donor_detail"),
]
