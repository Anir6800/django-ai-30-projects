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
    path("jobs/", views.job_list, name="job_list"),
    path("jobs/add/", views.job_create, name="job_create"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
    path("jobs/<int:pk>/edit/", views.job_update, name="job_update"),
    path("jobs/<int:pk>/delete/", views.job_delete, name="job_delete"),
    path("resumes/", views.resume_list, name="resume_list"),
    path("resumes/upload/", views.resume_upload, name="resume_upload"),
    path("resumes/<int:pk>/", views.resume_detail, name="resume_detail"),
    path("resumes/<int:pk>/delete/", views.resume_delete, name="resume_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("analyze/", views.analyze, name="analyze"),
    path("history/", views.analysis_list, name="analysis_list"),
    path("history/<int:pk>/", views.analysis_detail, name="analysis_detail"),
    path("history/<int:pk>/renew/", views.analysis_renew, name="analysis_renew"),
    path("history/<int:pk>/delete/", views.analysis_delete, name="analysis_delete"),
]
