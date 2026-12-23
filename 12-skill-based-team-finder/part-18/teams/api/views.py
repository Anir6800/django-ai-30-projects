from django.db.models import Q
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from teams.models import Invite, Profile, ProjectIdea, Skill
from teams.services.invites import InviteError, send_invite
from teams.services.matcher import rank_people

from .serializers import IdeaSerializer, InviteSerializer, SkillSerializer


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class IdeaViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = IdeaSerializer

    def get_queryset(self):
        return ProjectIdea.objects.visible_to(self.request.user).prefetch_related("skills")

    @action(detail=True)
    def matches(self, request, pk=None):
        """/api/ideas/5/matches/ gives the ranked students for your own idea."""
        idea = self.get_object()
        owner = Profile.objects.filter(user=request.user).first()
        if idea.owner != request.user or owner is None:
            raise ValidationError("You need a profile and your own idea.")
        people = Profile.objects.filter(is_open=True).exclude(user=request.user)
        ranked = rank_people(people.prefetch_related("skills"), owner, idea.missing_skills())
        return Response([
            {**match, "person": {"id": match["person"].pk, "name": match["person"].name}}
            for match in ranked
        ])


class InviteViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = InviteSerializer

    def get_queryset(self):
        user = self.request.user
        return Invite.objects.filter(Q(idea__owner=user) | Q(person__user=user))

    def perform_create(self, serializer):
        try:
            serializer.instance = send_invite(**serializer.validated_data)
        except InviteError as error:
            raise ValidationError(str(error))
