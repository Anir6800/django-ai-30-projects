from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("books", views.BookViewSet, basename="api-book")
router.register("reading", views.ReadingViewSet, basename="api-reading")
router.register("suggestions", views.SuggestionViewSet, basename="api-suggestion")

urlpatterns = router.urls
