from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("jobs", views.JobViewSet, basename="api-job")
router.register("analyses", views.AnalysisViewSet, basename="api-analysis")

urlpatterns = router.urls
