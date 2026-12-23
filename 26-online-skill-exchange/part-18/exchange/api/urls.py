from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet, basename="api-skill")
router.register("matches", views.MatchViewSet, basename="api-match")
router.register("requests", views.RequestViewSet, basename="api-request")

urlpatterns = router.urls
