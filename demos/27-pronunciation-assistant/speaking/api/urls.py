from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("phrases", views.PhraseViewSet, basename="api-phrase")
router.register("attempts", views.AttemptViewSet, basename="api-attempt")

urlpatterns = router.urls
