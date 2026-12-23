from rest_framework import mixins, viewsets

from news.models import Article
from news.services.reports import create_report

from .serializers import ArticleSerializer, ReportSerializer


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        return Article.objects.visible_to(self.request.user).select_related("category")


class ReportViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                    viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return self.request.user.reports.all()

    def perform_create(self, serializer):
        data = serializer.validated_data
        serializer.instance = create_report(self.request.user, **data)
