from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from exchange.models import Profile, Skill
from exchange.services.matcher import find_matches
from exchange.services.requests import RequestError, requests_of, send_request

from .serializers import RequestSerializer, SkillSerializer


def my_profile(user):
    profile = Profile.objects.filter(user=user).first()
    if profile is None:
        raise ValidationError("Please make your profile first.")
    return profile


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SkillSerializer

    def get_queryset(self):
        return Skill.objects.visible_to(self.request.user)


class MatchViewSet(viewsets.ViewSet):
    def list(self, request):
        people = Profile.objects.filter(is_open=True).exclude(user=request.user)
        matches = find_matches(my_profile(request.user), people)
        return Response([
            {**match, "person": {"id": match["person"].pk, "name": match["person"].name}}
            for match in matches
        ])


class RequestViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = RequestSerializer

    def get_queryset(self):
        return requests_of(self.request.user)

    def perform_create(self, serializer):
        data = serializer.validated_data
        try:
            serializer.instance = send_request(
                my_profile(self.request.user), data["receiver"], data["text"])
        except RequestError as error:
            raise ValidationError(str(error))
