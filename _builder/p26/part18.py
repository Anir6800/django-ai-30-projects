from text import K

def code(o):
    K.api_settings(o)
    o.write("exchange/api/serializers.py", '''
from rest_framework import serializers

from exchange.models import ExchangeRequest, Profile, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category", "description", "first_session"]


class RequestSerializer(serializers.ModelSerializer):
    text = serializers.CharField(max_length=1000, write_only=True)

    class Meta:
        model = ExchangeRequest
        fields = ["id", "sender", "receiver", "text", "sender_teaches", "receiver_teaches",
                  "score", "status", "created_at"]
        read_only_fields = ["sender", "sender_teaches", "receiver_teaches", "score", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Only students who agreed to be found can receive a request.
        self.fields["receiver"].queryset = Profile.objects.filter(is_open=True).exclude(user=user)
''')
    o.write("exchange/api/views.py", '''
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
''')
    o.write("exchange/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet, basename="api-skill")
router.register("matches", views.MatchViewSet, basename="api-match")
router.register("requests", views.RequestViewSet, basename="api-request")

urlpatterns = router.urls
''')

LESSON = K.L18(
    code=[("exchange/api/serializers.py", "class SkillSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("exchange/api/views.py", "class RequestViewSet", 13, "Send and read requests", ["Only your own requests are returned.", "It uses the same `send_request` as the web page."]),
          ("exchange/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/skills/` returns skills as JSON", "`/api/matches/` returns your swap partners with scores", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Please make your profile first.`", "Fill in your profile on the website.")],
    task=["Install Django REST Framework.", "Create a read-only API for skills.", "Create APIs for matches and requests.", "Allow only logged-in users."],
    done=["/api/skills/ shows JSON after login", "A POST to /api/requests/ creates a new request"],
    extra="Add an API that lists the messages of one accepted request.")
