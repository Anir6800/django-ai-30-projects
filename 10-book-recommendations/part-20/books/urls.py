from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("books/", views.book_list, name="book_list"),
    path("books/add/", views.book_create, name="book_create"),
    path("books/<int:pk>/", views.book_detail, name="book_detail"),
    path("books/<int:pk>/edit/", views.book_update, name="book_update"),
    path("books/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("books/<int:pk>/reading/", views.reading_save, name="reading_save"),
    path("reading/", views.reading_list, name="reading_list"),
    path("reading/<int:pk>/delete/", views.reading_delete, name="reading_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("suggest/", views.suggest, name="suggest"),
    path("history/", views.suggestion_list, name="suggestion_list"),
    path("history/<int:pk>/", views.suggestion_detail, name="suggestion_detail"),
    path("history/<int:pk>/delete/", views.suggestion_delete, name="suggestion_delete"),
]
