from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("areas", views.AreaViewSet, basename="api-areas")
router.register("bookings", views.BookingViewSet, basename="api-bookings")

urlpatterns = router.urls
