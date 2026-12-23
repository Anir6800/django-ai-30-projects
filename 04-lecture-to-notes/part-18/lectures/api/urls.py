from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("lectures", views.LectureViewSet, basename="api-lecture")
router.register("notes", views.NoteSetViewSet, basename="api-notes")

urlpatterns = router.urls
