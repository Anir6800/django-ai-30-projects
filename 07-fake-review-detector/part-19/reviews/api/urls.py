from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("reviews", views.ReviewViewSet, basename="api-review")
router.register("checks", views.CheckViewSet, basename="api-check")

urlpatterns = router.urls
