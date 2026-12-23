from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("items", views.ItemViewSet, basename="api-item")
router.register("cities", views.CityViewSet, basename="api-city")
router.register("plans", views.PlanViewSet, basename="api-plan")

urlpatterns = router.urls
