from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("exercises", views.ExerciseViewSet, basename="api-exercise")
router.register("plans", views.PlanViewSet, basename="api-plan")

urlpatterns = router.urls
