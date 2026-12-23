from common import L18, rest
from text import K


def code(o):
    o = K.ops(o)
    rest(o)
    o.write("books/api/serializers.py", '''
from rest_framework import serializers

from books.models import MOODS, Book, Reading, Suggestion


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "author", "genre", "moods", "year", "description"]


class ReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reading
        fields = ["id", "book", "status", "rating"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the books that they can see.
        self.fields["book"].queryset = Book.objects.visible_to(self.context["request"].user)

    def validate(self, data):
        user, old = self.context["request"].user, self.instance
        status = data.get("status", old.status if old else "want")
        rating = data.get("rating", old.rating if old else None)
        if rating and status != "finished":
            raise serializers.ValidationError("You can rate a book only after you finish it.")
        book = data.get("book")
        if book and user.readings.filter(book=book).exclude(pk=old.pk if old else None).exists():
            raise serializers.ValidationError("This book is already on your list.")
        return data


class SuggestionSerializer(serializers.ModelSerializer):
    moods = serializers.MultipleChoiceField(choices=MOODS)

    class Meta:
        model = Suggestion
        fields = ["id", "moods", "genre", "items", "note", "note_source", "created_at"]
        read_only_fields = ["items", "note", "note_source"]
''')
    o.write("books/api/views.py", '''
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
''')
    o.write("books/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("books", views.BookViewSet, basename="api-book")
router.register("reading", views.ReadingViewSet, basename="api-reading")
router.register("suggestions", views.SuggestionViewSet, basename="api-suggestion")

urlpatterns = router.urls
''')


LESSON = K.lesson(L18,
    analogy="A website is a printed book with pages and pictures. An API is the plain text of that book. Another program can take the text and print it in its own style.",
    code=[("books/api/serializers.py", "class BookSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("books/api/views.py", "class ReadingViewSet", 8, "Read, add, change, delete", ["Only the user's own list is returned.", "The owner comes from the login, never from the data."]),
          ("books/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/books/` returns books as JSON", "Sending moods to `/api/suggestions/` creates a result", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`This book is already on your list`", "Change the old row with PATCH. Do not send a second POST.")],
    task=["Install Django REST Framework.", "Create a read-only API for books.", "Create an API for the user's reading list.", "Create an API that makes and saves suggestions."],
    done=["/api/books/ shows JSON after login", "A POST to /api/suggestions/ creates a new result"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse make_suggestion in the API?", "One place for the logic means fewer bugs.")])
