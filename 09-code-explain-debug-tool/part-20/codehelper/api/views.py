from rest_framework import mixins, viewsets

from codehelper.models import Snippet
from codehelper.services.reports import run_report

from .serializers import SnippetSerializer, ReportSerializer


class SnippetViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SnippetSerializer

    def get_queryset(self):
        return Snippet.objects.visible_to(self.request.user)


class ReportViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return self.request.user.reports.all()

    def perform_create(self, serializer):
        serializer.instance = run_report(self.request.user, **serializer.validated_data)
