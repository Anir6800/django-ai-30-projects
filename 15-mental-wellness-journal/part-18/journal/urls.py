from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("help/", views.help_page, name="help"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("entries/", views.entry_list, name="entry_list"),
    path("entries/add/", views.entry_create, name="entry_create"),
    path("entries/<int:pk>/", views.entry_detail, name="entry_detail"),
    path("entries/<int:pk>/edit/", views.entry_update, name="entry_update"),
    path("entries/<int:pk>/delete/", views.entry_delete, name="entry_delete"),
    path("entries/<int:pk>/reflect/", views.reflect, name="reflect"),
    path("patterns/", views.patterns, name="patterns"),
    path("privacy/", views.privacy, name="privacy"),
    path("unlock/", views.unlock, name="unlock"),
    path("lock/", views.lock_now, name="lock_now"),
    path("remove-pin/", views.remove_pin, name="remove_pin"),
    path("export/", views.export, name="export"),
    path("delete-all/", views.delete_all, name="delete_all"),
]
