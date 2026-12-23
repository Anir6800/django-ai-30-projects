from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("ideas", views.IdeaViewSet, basename="api-idea")
router.register("invites", views.InviteViewSet, basename="api-invite")

urlpatterns = router.urls
