from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("places", views.PlaceViewSet, basename="api-places")
router.register("trips", views.TripViewSet, basename="api-trips")
router.register("plans", views.PlanViewSet, basename="api-plans")

urlpatterns = router.urls
