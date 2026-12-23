from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("places", views.PlaceViewSet)
router.register("items", views.ItemViewSet)
router.register("claims", views.ClaimViewSet, basename="api-claim")

urlpatterns = router.urls
