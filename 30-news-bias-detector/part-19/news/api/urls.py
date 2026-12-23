from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("articles", views.ArticleViewSet, basename="api-article")
router.register("reports", views.ReportViewSet, basename="api-report")

urlpatterns = router.urls
