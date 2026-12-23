from rest_framework import mixins, viewsets

from books.models import Book
from books.services.suggest import make_suggestion

from .serializers import BookSerializer, ReadingSerializer, SuggestionSerializer


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BookSerializer

    def get_queryset(self):
        return Book.objects.visible_to(self.request.user)


class ReadingViewSet(viewsets.ModelViewSet):
    serializer_class = ReadingSerializer

    def get_queryset(self):
        return self.request.user.readings.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class SuggestionViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                        viewsets.ReadOnlyModelViewSet):
    serializer_class = SuggestionSerializer

    def get_queryset(self):
        return self.request.user.suggestions.all()

    def perform_create(self, serializer):
        moods = sorted(serializer.validated_data["moods"])
        genre = serializer.validated_data.get("genre", "")
        serializer.instance = make_suggestion(self.request.user, moods, genre)
