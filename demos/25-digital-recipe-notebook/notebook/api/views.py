from rest_framework import viewsets

from notebook.models import Recipe

from .serializers import PlannedMealSerializer, RecipeSerializer, ShoppingListSerializer


class RecipeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        return Recipe.objects.visible_to(self.request.user).prefetch_related("ingredients")


class PlannedMealViewSet(viewsets.ModelViewSet):
    serializer_class = PlannedMealSerializer

    def get_queryset(self):
        return self.request.user.planned_meals.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ShoppingListViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ShoppingListSerializer

    def get_queryset(self):
        return self.request.user.shopping_lists.prefetch_related("items")
