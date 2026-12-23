from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("templates/", views.email_template_list, name="email_template_list"),
    path("templates/<int:pk>/", views.email_template_detail, name="email_template_detail"),
]
