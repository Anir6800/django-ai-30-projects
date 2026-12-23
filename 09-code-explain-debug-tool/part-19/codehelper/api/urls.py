from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("snippets", views.SnippetViewSet, basename="api-snippet")
router.register("reports", views.ReportViewSet, basename="api-report")

urlpatterns = router.urls
