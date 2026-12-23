from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("providers", views.ProviderViewSet, basename="api-providers")
router.register("bookings", views.BookingViewSet, basename="api-bookings")

urlpatterns = router.urls
