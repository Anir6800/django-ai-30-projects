from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("activities", views.ActivityViewSet)
router.register("entries", views.EntryViewSet, basename="api-entry")

urlpatterns = router.urls
