from rest_framework import mixins, viewsets

from docs.models import Document
from docs.services.history import create_summary

from .serializers import DocumentSerializer, SummarySerializer


class DocumentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DocumentSerializer

    def get_queryset(self):
        return Document.objects.visible_to(self.request.user).select_related("category")


class SummaryViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = SummarySerializer

    def get_queryset(self):
        return self.request.user.summaries.all()

    def perform_create(self, serializer):
        data = serializer.validated_data
        serializer.instance = create_summary(self.request.user, **data)
