from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("pets", views.PetViewSet, basename="api-pets")
router.register("reminders", views.ReminderViewSet, basename="api-reminders")

urlpatterns = router.urls
