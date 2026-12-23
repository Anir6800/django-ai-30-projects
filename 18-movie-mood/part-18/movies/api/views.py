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
