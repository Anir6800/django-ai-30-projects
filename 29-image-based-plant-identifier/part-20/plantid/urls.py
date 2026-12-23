from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("plants/", views.plant_list, name="plant_list"),
    path("plants/add/", views.plant_create, name="plant_create"),
    path("plants/<int:pk>/", views.plant_detail, name="plant_detail"),
    path("plants/<int:pk>/edit/", views.plant_update, name="plant_update"),
    path("plants/<int:pk>/delete/", views.plant_delete, name="plant_delete"),
    path("leaves/", views.leaf_list, name="leaf_list"),
    path("leaves/upload/", views.leaf_upload, name="leaf_upload"),
    path("leaves/<int:pk>/", views.leaf_detail, name="leaf_detail"),
    path("leaves/<int:pk>/answers/", views.leaf_update, name="leaf_update"),
    path("leaves/<int:pk>/photo/", views.leaf_photo, name="leaf_photo"),
    path("leaves/<int:pk>/identify/", views.leaf_identify, name="leaf_identify"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.result_list, name="result_list"),
    path("history/<int:pk>/", views.result_detail, name="result_detail"),
    path("history/<int:pk>/choose/<int:match_pk>/", views.result_choose, name="result_choose"),
    path("history/<int:pk>/delete/", views.result_delete, name="result_delete"),
    path("leaves/<int:pk>/delete/", views.leaf_delete, name="leaf_delete"),
]
