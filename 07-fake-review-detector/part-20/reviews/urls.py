from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("reviews/", views.review_list, name="review_list"),
    path("reviews/add/", views.review_create, name="review_create"),
    path("reviews/import/", views.review_import, name="review_import"),
    path("reviews/<int:pk>/", views.review_detail, name="review_detail"),
    path("reviews/<int:pk>/edit/", views.review_update, name="review_update"),
    path("reviews/<int:pk>/delete/", views.review_delete, name="review_delete"),
    path("check/", views.check_review, name="check_review"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.check_list, name="check_list"),
    path("history/<int:pk>/", views.check_detail, name="check_detail"),
    path("history/<int:pk>/delete/", views.check_delete, name="check_delete"),
]
