from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("products", views.ProductViewSet)
router.register("offers", views.OfferViewSet, basename="api-offer")

urlpatterns = router.urls
