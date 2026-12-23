from rest_framework import mixins, viewsets

from reviews.models import Review
from reviews.services.checker import run_check

from .serializers import ReviewSerializer, CheckSerializer


class ReviewViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Review.objects.visible_to(self.request.user)


class CheckViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = CheckSerializer

    def get_queryset(self):
        return self.request.user.checks.all()

    def perform_create(self, serializer):
        serializer.instance = run_check(self.request.user, **serializer.validated_data)
