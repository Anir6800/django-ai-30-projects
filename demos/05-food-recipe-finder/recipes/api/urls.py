from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("ingredients", views.IngredientViewSet)
router.register("recipes", views.RecipeViewSet, basename="api-recipe")
router.register("searches", views.SearchViewSet, basename="api-search")

urlpatterns = router.urls
