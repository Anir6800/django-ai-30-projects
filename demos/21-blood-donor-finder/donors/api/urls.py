from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("areas", views.AreaViewSet, basename="api-areas")
router.register("donors", views.DonorViewSet, basename="api-donors")
router.register("needs", views.NeedViewSet, basename="api-needs")
router.register("requests", views.ContactRequestViewSet, basename="api-requests")

urlpatterns = router.urls
