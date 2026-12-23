from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("expenses", views.ExpenseViewSet, basename="api-expense")
router.register("reports", views.ReportViewSet, basename="api-report")

urlpatterns = router.urls
