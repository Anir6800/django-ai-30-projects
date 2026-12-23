from text import K

def code(o):
    K.api_settings(o)
    o.write("teams/api/serializers.py", '''
from rest_framework import serializers

from teams.models import Invite, Profile, ProjectIdea, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category"]


class IdeaSerializer(serializers.ModelSerializer):
    skills = serializers.SlugRelatedField("name", many=True, read_only=True)

    class Meta:
        model = ProjectIdea
        fields = ["id", "title", "topic", "summary", "skills", "created_at"]


class InviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invite
        fields = ["id", "idea", "person", "message", "score", "covers", "status", "created_at"]
        read_only_fields = ["score", "covers", "status"]
        validators = []  # send_invite checks for an old invite

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can invite only for their own ideas, and only open profiles.
        self.fields["idea"].queryset = ProjectIdea.objects.filter(owner=user)
        self.fields["person"].queryset = Profile.objects.filter(is_open=True).exclude(user=user)
''')
    o.write("teams/api/views.py", '''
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
''')
    o.write("teams/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("ideas", views.IdeaViewSet, basename="api-idea")
router.register("invites", views.InviteViewSet, basename="api-invite")

urlpatterns = router.urls
''')

LESSON = K.L18(
    code=[("teams/api/serializers.py", "class IdeaSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "`SlugRelatedField` shows skill names, not numbers."]),
          ("teams/api/views.py", "class InviteViewSet", 12, "Send and read invites", ["Only invites you sent or received are returned.", "It uses the same `send_invite` as the web page."]),
          ("teams/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/ideas/` returns ideas as JSON", "`/api/ideas/<number>/matches/` returns the ranked students for your idea", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use the number of your own idea.")],
    task=["Install Django REST Framework.", "Create read-only APIs for skills and ideas.", "Create an API that lists and sends invites.", "Allow only logged-in users."],
    done=["/api/ideas/ shows JSON after login", "No API answer contains a phone number or email"],
    extra="Add an API action to accept or decline an invite.")
