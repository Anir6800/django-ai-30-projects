from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("find/", views.find, name="find"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("areas/", views.area_list, name="area_list"),
    path("areas/add/", views.area_create, name="area_create"),
    path("areas/<int:pk>/", views.area_detail, name="area_detail"),
    path("areas/<int:pk>/edit/", views.area_update, name="area_update"),
    path("areas/<int:pk>/delete/", views.area_delete, name="area_delete"),
    path("areas/<int:pk>/busy/", views.area_busy, name="area_busy"),
    path("areas/<int:pk>/book/", views.booking_create, name="booking_create"),
    path("areas/<int:pk>/bookings/", views.area_bookings, name="area_bookings"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("bookings/<int:pk>/", views.booking_detail, name="booking_detail"),
]
