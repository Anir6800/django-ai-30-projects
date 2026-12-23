from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from fitness.models import Exercise, Profile
from fitness.services.plans import mark_done, save_plan

from .serializers import ExerciseSerializer, LogSerializer, PlanSerializer


class ExerciseViewSet(viewsets.ModelViewSet):
    serializer_class = ExerciseSerializer

    def get_queryset(self):
        """Read the samples and your own exercises. Change only your own."""
        if self.request.method in SAFE_METHODS:
            return Exercise.objects.visible_to(self.request.user)
        return Exercise.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class PlanViewSet(mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return self.request.user.plans.all()

    def create(self, request):
        """POST without data builds and saves a new week from your profile."""
        if not Profile.objects.filter(user=request.user).exists():
            raise ValidationError("Fill in your profile on the website first.")
        return Response(PlanSerializer(save_plan(request.user)).data, status=201)

    @action(detail=True, methods=["post"], serializer_class=LogSerializer)
    def done(self, request, pk=None):
        serializer = LogSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            log = mark_done(self.get_object(), data["day"], data.get("effort", 2))
        except ValueError as error:
            raise ValidationError(str(error))
        return Response(LogSerializer(log).data)
