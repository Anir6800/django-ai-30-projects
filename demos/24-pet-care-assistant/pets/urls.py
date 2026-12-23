from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("pets/", views.pet_list, name="pet_list"),
    path("pets/add/", views.pet_create, name="pet_create"),
    path("pets/<int:pk>/", views.pet_detail, name="pet_detail"),
    path("pets/<int:pk>/edit/", views.pet_update, name="pet_update"),
    path("pets/<int:pk>/delete/", views.pet_delete, name="pet_delete"),
    path("pets/<int:pk>/reminders/add/", views.reminder_create, name="reminder_create"),
    path("pets/<int:pk>/tips/", views.pet_tips, name="pet_tips"),
    path("history/", views.history, name="history"),
    path("reminders/email/", views.email_settings, name="email_settings"),
    path("reminders/", views.reminder_list, name="reminder_list"),
    path("reminders/<int:pk>/done/", views.reminder_done, name="reminder_done"),
    path("reminders/<int:pk>/delete/", views.reminder_delete, name="reminder_delete"),
]
