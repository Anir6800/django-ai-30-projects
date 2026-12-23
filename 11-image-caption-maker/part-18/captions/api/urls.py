from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("topics", views.TopicViewSet)
router.register("posts", views.PostViewSet, basename="api-post")
router.register("suggestions", views.SuggestionViewSet, basename="api-suggestion")

urlpatterns = router.urls
