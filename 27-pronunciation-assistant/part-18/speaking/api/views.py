from rest_framework import mixins, viewsets

from speaking.models import Phrase
from speaking.services.practice import save_attempt

from .serializers import AttemptSerializer, PhraseSerializer


class PhraseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PhraseSerializer

    def get_queryset(self):
        return Phrase.objects.visible_to(self.request.user).select_related("language")


class AttemptViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = AttemptSerializer

    def get_queryset(self):
        return self.request.user.attempts.all()

    def perform_create(self, serializer):
        serializer.instance = save_attempt(self.request.user, **serializer.validated_data)
