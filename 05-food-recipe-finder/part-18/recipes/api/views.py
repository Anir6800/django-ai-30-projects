from rest_framework import mixins, viewsets

from recipes.models import Ingredient, Recipe
from recipes.services.search import run_search

from .serializers import IngredientSerializer, RecipeSerializer, SearchSerializer


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer


class RecipeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        return Recipe.objects.visible_to(self.request.user)


class SearchViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                    viewsets.ReadOnlyModelViewSet):
    serializer_class = SearchSerializer

    def get_queryset(self):
        return self.request.user.searches.all()

    def perform_create(self, serializer):
        serializer.instance = run_search(self.request.user, **serializer.validated_data)
