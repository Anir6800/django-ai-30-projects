from rest_framework import mixins, viewsets

from writer.models import Draft
from writer.services.rewriter import run_rewrite

from .serializers import DraftSerializer, RewriteSerializer


class DraftViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DraftSerializer

    def get_queryset(self):
        return Draft.objects.visible_to(self.request.user)


class RewriteViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = RewriteSerializer

    def get_queryset(self):
        return self.request.user.rewrites.all()

    def perform_create(self, serializer):
        serializer.instance = run_rewrite(self.request.user, **serializer.validated_data)
