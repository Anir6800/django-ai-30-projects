from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("plants", views.PlantViewSet, basename="api-plant")
router.register("identifications", views.IdentificationViewSet, basename="api-result")

urlpatterns = router.urls
