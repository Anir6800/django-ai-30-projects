import kit
from text import K


def code(o):
    o = K.ops(o)
    kit.api_setup(o)
    o.write("speaking/api/serializers.py", '''
from rest_framework import serializers

from speaking.models import Attempt, Phrase


class PhraseSerializer(serializers.ModelSerializer):
    language = serializers.CharField(source="language.name")

    class Meta:
        model = Phrase
        fields = ["id", "language", "level", "text", "meaning"]


class AttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attempt
        fields = ["id", "phrase", "said", "by_voice", "score", "words", "missed",
                  "tip", "tip_source", "created_at"]
        read_only_fields = ["score", "words", "missed", "tip", "tip_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the phrases they can see.
        user = self.context["request"].user
        self.fields["phrase"].queryset = Phrase.objects.visible_to(user)
''')
    o.write("speaking/api/views.py", '''
from rest_framework import mixins, viewsets

from speaking.models import Phrase
from speaking.services.practice import save_attempt

from .serializers import AttemptSerializer, PhraseSerializer


class PhraseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PhraseSerializer

    def get_queryset(self):
        return Phrase.objects.visible_to(self.request.user).select_related("language")


class AttemptViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = AttemptSerializer

    def get_queryset(self):
        return self.request.user.attempts.all()

    def perform_create(self, serializer):
        serializer.instance = save_attempt(self.request.user, **serializer.validated_data)
''')
    o.write("speaking/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("phrases", views.PhraseViewSet, basename="api-phrase")
router.register("attempts", views.AttemptViewSet, basename="api-attempt")

urlpatterns = router.urls
''')


LESSON = K.lesson(kit.L18,
    code=[("speaking/api/serializers.py", "class PhraseSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "`source` shows the language's name, not its number."]),
          ("speaking/api/views.py", "class AttemptViewSet", 9, "List, open, create, delete", ["Only the user's own attempts are returned.", "It uses the same `save_attempt` as the web page."]),
          ("speaking/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/phrases/` returns phrases as JSON", "Sending a phrase number and a text to `/api/attempts/` saves an attempt", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use a phrase number from `/api/phrases/`.")],
    task=["Install Django REST Framework.", "Create a read-only API for phrases.", "Create an API that checks and saves an attempt.", "Allow only logged-in users."],
    done=["/api/phrases/ shows JSON after login", "A POST to /api/attempts/ creates a new attempt"])
