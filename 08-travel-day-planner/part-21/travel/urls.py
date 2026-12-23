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
    path("dashboard/", views.dashboard, name="dashboard"),
    path("places/", views.place_list, name="place_list"),
    path("places/add/", views.place_create, name="place_create"),
    path("places/<int:pk>/", views.place_detail, name="place_detail"),
    path("places/<int:pk>/edit/", views.place_update, name="place_update"),
    path("places/<int:pk>/delete/", views.place_delete, name="place_delete"),
    path("trips/add/", views.trip_create, name="trip_create"),
    path("trips/<int:pk>/", views.trip_detail, name="trip_detail"),
    path("trips/<int:pk>/delete/", views.trip_delete, name="trip_delete"),
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/<int:pk>/", views.plan_detail, name="plan_detail"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
]
