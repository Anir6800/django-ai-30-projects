from rest_framework import mixins, viewsets

from analyzer.models import JobDescription, Skill
from analyzer.services.analysis import run_analysis

from .serializers import AnalysisSerializer, JobSerializer, SkillSerializer


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class JobViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobSerializer

    def get_queryset(self):
        return JobDescription.objects.visible_to(self.request.user)


class AnalysisViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                      viewsets.ReadOnlyModelViewSet):
    serializer_class = AnalysisSerializer

    def get_queryset(self):
        return self.request.user.analyses.all()

    def perform_create(self, serializer):
        serializer.instance = run_analysis(self.request.user, **serializer.validated_data)
