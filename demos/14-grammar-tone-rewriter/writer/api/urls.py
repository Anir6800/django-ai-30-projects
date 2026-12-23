from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("drafts", views.DraftViewSet, basename="api-draft")
router.register("rewrites", views.RewriteViewSet, basename="api-rewrite")

urlpatterns = router.urls
