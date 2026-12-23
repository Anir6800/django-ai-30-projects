from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("documents", views.DocumentViewSet, basename="api-document")
router.register("summaries", views.SummaryViewSet, basename="api-summary")

urlpatterns = router.urls
