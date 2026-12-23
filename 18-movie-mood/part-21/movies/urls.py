from django.urls import path

from . import chat_views, views

urlpatterns = [
    path("chat/", chat_views.chat_history, name="chat_history"),
    path("chat/send/", chat_views.chat_send, name="chat_send"),
    path("chat/clear/", chat_views.chat_clear, name="chat_clear"),
    path("how-we-use-ai/", chat_views.ai_page, name="ai_page"),
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("movies/", views.movie_list, name="movie_list"),
    path("movies/add/", views.movie_create, name="movie_create"),
    path("movies/<int:pk>/", views.movie_detail, name="movie_detail"),
    path("movies/<int:pk>/edit/", views.movie_update, name="movie_update"),
    path("movies/<int:pk>/delete/", views.movie_delete, name="movie_delete"),
    path("movies/<int:pk>/watch/", views.watch_save, name="watch_save"),
    path("watchlist/", views.watchlist, name="watchlist"),
    path("watchlist/<int:pk>/delete/", views.watch_delete, name="watch_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("pick/", views.pick, name="pick"),
    path("history/", views.pick_list, name="pick_list"),
    path("history/<int:pk>/", views.pick_detail, name="pick_detail"),
    path("history/<int:pk>/delete/", views.pick_delete, name="pick_delete"),
]
