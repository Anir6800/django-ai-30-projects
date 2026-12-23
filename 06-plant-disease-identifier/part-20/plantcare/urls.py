from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("diseases/", views.disease_list, name="disease_list"),
    path("diseases/add/", views.disease_create, name="disease_create"),
    path("diseases/<int:pk>/", views.disease_detail, name="disease_detail"),
    path("diseases/<int:pk>/edit/", views.disease_update, name="disease_update"),
    path("diseases/<int:pk>/delete/", views.disease_delete, name="disease_delete"),
    path("leaves/", views.leaf_list, name="leaf_list"),
    path("leaves/upload/", views.leaf_upload, name="leaf_upload"),
    path("leaves/<int:pk>/", views.leaf_detail, name="leaf_detail"),
    path("leaves/<int:pk>/photo/", views.leaf_photo, name="leaf_photo"),
    path("leaves/<int:pk>/check/", views.leaf_check, name="leaf_check"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.checkup_list, name="checkup_list"),
    path("history/<int:pk>/", views.checkup_detail, name="checkup_detail"),
    path("history/<int:pk>/delete/", views.checkup_delete, name="checkup_delete"),
    path("leaves/<int:pk>/delete/", views.leaf_delete, name="leaf_delete"),
]
