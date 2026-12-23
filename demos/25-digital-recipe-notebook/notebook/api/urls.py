from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("recipes", views.RecipeViewSet, basename="api-recipe")
router.register("plan", views.PlannedMealViewSet, basename="api-plan")
router.register("shopping", views.ShoppingListViewSet, basename="api-shopping")

urlpatterns = router.urls
