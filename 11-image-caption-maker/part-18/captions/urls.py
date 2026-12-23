from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("posts/", views.post_list, name="post_list"),
    path("posts/add/", views.post_create, name="post_create"),
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),
    path("posts/<int:pk>/edit/", views.post_update, name="post_update"),
    path("posts/<int:pk>/delete/", views.post_delete, name="post_delete"),
    path("posts/<int:pk>/photo/", views.post_photo, name="post_photo"),
    path("posts/<int:pk>/suggest/", views.post_suggest, name="post_suggest"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.suggestion_list, name="suggestion_list"),
    path("history/<int:pk>/", views.suggestion_detail, name="suggestion_detail"),
    path("history/<int:pk>/use/<int:number>/", views.suggestion_use, name="suggestion_use"),
    path("history/<int:pk>/delete/", views.suggestion_delete, name="suggestion_delete"),
]
