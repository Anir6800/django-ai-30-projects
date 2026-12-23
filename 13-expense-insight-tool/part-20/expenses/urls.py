from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
    path("expenses/", views.expense_list, name="expense_list"),
    path("expenses/add/", views.expense_create, name="expense_create"),
    path("expenses/<int:pk>/", views.expense_detail, name="expense_detail"),
    path("expenses/<int:pk>/edit/", views.expense_update, name="expense_update"),
    path("expenses/<int:pk>/delete/", views.expense_delete, name="expense_delete"),
    path("import/", views.import_csv, name="import_csv"),
    path("budgets/", views.budgets, name="budgets"),
    path("insights/", views.insights, name="insights"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.report_list, name="report_list"),
    path("history/<int:pk>/", views.report_detail, name="report_detail"),
    path("history/<int:pk>/delete/", views.report_delete, name="report_delete"),
]
