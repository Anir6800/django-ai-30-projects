from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("templates/", views.email_template_list, name="email_template_list"),
    path("templates/add/", views.email_template_create, name="email_template_create"),
    path("templates/<int:pk>/", views.email_template_detail, name="email_template_detail"),
    path("templates/<int:pk>/edit/", views.email_template_update, name="email_template_update"),
    path("templates/<int:pk>/delete/", views.email_template_delete, name="email_template_delete"),
    path("inbox/", views.inbox, name="inbox"),
    path("inbox/add/", views.received_email_create, name="received_email_create"),
    path("inbox/<int:pk>/", views.received_email_detail, name="received_email_detail"),
    path("inbox/<int:pk>/delete/", views.received_email_delete, name="received_email_delete"),
    path("reply/", views.write_reply, name="write_reply"),
]
