from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("crops", views.CropViewSet)
router.register("diseases", views.DiseaseViewSet, basename="api-disease")
router.register("checkups", views.CheckupViewSet, basename="api-checkup")

urlpatterns = router.urls
