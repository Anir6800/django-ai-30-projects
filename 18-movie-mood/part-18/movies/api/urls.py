from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("movies", views.MovieViewSet, basename="api-movie")
router.register("watchlist", views.WatchItemViewSet, basename="api-watch")
router.register("picks", views.PickViewSet, basename="api-pick")

urlpatterns = router.urls
