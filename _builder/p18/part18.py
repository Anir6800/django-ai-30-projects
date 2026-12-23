from common import L18, rest
from text import K


def code(o):
    o = K.ops(o)
    rest(o)
    o.write("movies/api/serializers.py", '''
from rest_framework import serializers

from movies.models import MOODS, Movie, Pick, WatchItem


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ["id", "title", "genre", "moods", "language", "minutes",
                  "year", "description"]


class WatchItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WatchItem
        fields = ["id", "movie", "status", "rating"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the films that they can see.
        self.fields["movie"].queryset = Movie.objects.visible_to(self.context["request"].user)

    def validate(self, data):
        user, old = self.context["request"].user, self.instance
        status = data.get("status", old.status if old else "want")
        rating = data.get("rating", old.rating if old else None)
        if rating and status != "watched":
            raise serializers.ValidationError("You can rate a film only after you watch it.")
        movie = data.get("movie")
        others = user.watchlist.exclude(pk=old.pk if old else None)
        if movie and others.filter(movie=movie).exists():
            raise serializers.ValidationError("This film is already on your list.")
        return data


class PickSerializer(serializers.ModelSerializer):
    moods = serializers.MultipleChoiceField(choices=MOODS)

    class Meta:
        model = Pick
        fields = ["id", "moods", "genre", "language", "max_minutes",
                  "items", "source", "created_at"]
        read_only_fields = ["items", "source"]
''')
    o.write("movies/api/views.py", '''
from rest_framework import mixins, viewsets

from movies.models import Movie
from movies.services.make_pick import make_pick

from .serializers import MovieSerializer, PickSerializer, WatchItemSerializer


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MovieSerializer

    def get_queryset(self):
        return Movie.objects.visible_to(self.request.user)


class WatchItemViewSet(viewsets.ModelViewSet):
    serializer_class = WatchItemSerializer

    def get_queryset(self):
        return self.request.user.watchlist.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class PickViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PickSerializer

    def get_queryset(self):
        return self.request.user.picks.all()

    def perform_create(self, serializer):
        wishes = dict(serializer.validated_data)
        wishes["moods"] = sorted(wishes["moods"])
        serializer.instance = make_pick(self.request.user, **wishes)
''')
    o.write("movies/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("movies", views.MovieViewSet, basename="api-movie")
router.register("watchlist", views.WatchItemViewSet, basename="api-watch")
router.register("picks", views.PickViewSet, basename="api-pick")

urlpatterns = router.urls
''')


LESSON = K.lesson(L18,
    analogy="In a cinema hall, one projector sends the same film to a big screen. An API sends the same data to many screens: a website, a phone or a smart TV.",
    code=[("movies/api/serializers.py", "class MovieSerializer", 5, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("movies/api/views.py", "class WatchItemViewSet", 8, "Read, add, change, delete", ["Only the user's own list is returned.", "The owner comes from the login, never from the data."]),
          ("movies/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/movies/` returns films as JSON", "Sending moods to `/api/picks/` creates a result", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`This film is already on your list`", "Change the old row with PATCH. Do not send a second POST.")],
    task=["Install Django REST Framework.", "Create a read-only API for films.", "Create an API for the user's watchlist.", "Create an API that finds films and saves the result."],
    done=["/api/movies/ shows JSON after login", "A POST to /api/picks/ creates a new result"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse make_pick in the API?", "One place for the logic means fewer bugs.")])
