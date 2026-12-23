from text import K

def code(o):
    K.api_settings(o)
    o.replace("config/settings.py", '''    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
''', '''    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
        'journal.api.permissions.JournalIsOpen',
    ],
''')
    o.write("journal/api/permissions.py", '''
from rest_framework.permissions import BasePermission

from journal.services.lock import is_open


class JournalIsOpen(BasePermission):
    """The PIN protects the API too, not only the web pages."""
    message = "The journal is locked. Open it on the website first."

    def has_permission(self, request, view):
        return is_open(request)
''')
    o.write("journal/api/serializers.py", '''
from rest_framework import serializers

from journal.models import Activity, Entry, Reflection
from journal.services.safety import needs_help


class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = ["id", "title", "steps", "minutes"]


class ReflectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reflection
        fields = ["id", "text", "source", "created_at"]


class EntrySerializer(serializers.ModelSerializer):
    needs_help = serializers.SerializerMethodField()
    reflections = ReflectionSerializer(many=True, read_only=True)
    feelings = serializers.MultipleChoiceField(choices=Entry.FEELINGS, required=False)

    class Meta:
        model = Entry
        fields = ["id", "date", "mood", "feelings", "text", "needs_help", "reflections"]

    def get_needs_help(self, entry):
        """An app that uses this API must show the help contacts when this is true."""
        return needs_help(entry.text)

    def validate_feelings(self, value):
        return sorted(value)  # a set cannot be saved as JSON
''')
    o.write("journal/api/views.py", '''
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from journal.models import Activity
from journal.services.ai import HelpFirst
from journal.services.data import save_reflection

from .serializers import ActivitySerializer, EntrySerializer, ReflectionSerializer

HELP = {
    "help": "Please talk to someone now. You do not have to carry this alone.",
    "tele_manas": "14416", "emergency": "112",
}


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Activity.objects.all()
    serializer_class = ActivitySerializer


class EntryViewSet(viewsets.ModelViewSet):
    serializer_class = EntrySerializer

    def get_queryset(self):
        return self.request.user.entries.prefetch_related("reflections")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def reflect(self, request, pk=None):
        """Send {"allow_ai": true} only after the user said yes for this entry."""
        try:
            reflection = save_reflection(
                self.get_object(), request.data.get("allow_ai") is True)
        except HelpFirst:
            return Response(HELP)
        return Response(ReflectionSerializer(reflection).data, status=201)
''')
    o.write("journal/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("activities", views.ActivityViewSet)
router.register("entries", views.EntryViewSet, basename="api-entry")

urlpatterns = router.urls
''')

LESSON = K.L18(
    code=[("journal/api/serializers.py", "def get_needs_help", 3, "Safety in the API too", ["Every entry says if help contacts must be shown.", "A mobile app does not have to guess."]),
          ("journal/api/permissions.py", "class JournalIsOpen", 6, "The PIN protects the API", ["Without this class the PIN could be skipped.", "It is active for every API address."]),
          ("journal/api/views.py", "def reflect", 8, "Permission for each entry", ["Only a real `true` counts as yes.", "Crisis words return help contacts, never an AI text."])],
    build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `journal/api/`.", "Write the permission, serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in, open the journal and visit `/api/`."],
    expected=["`/api/entries/` returns your own entries as JSON", "A locked journal answers `403 Forbidden`", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website and type your PIN first, if you use one."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("The PIN works on pages but not in the API", "Add `JournalIsOpen` to the default permissions.")],
    task=["Install Django REST Framework.", "Create a read-only API for activities.", "Create an API for the user's own entries.", "Protect the API with login and the PIN."],
    done=["/api/entries/ shows JSON after login", "A locked journal is also locked in the API"],
    extra="Add a mood filter to the API, for example /api/entries/?mood=4.",
    quiz=[("In which format does our API send data?", "JSON"),
          ("Why does the API need the PIN check too?", "Otherwise someone could read the journal through the API."),
          ("Why must allow_ai be sent for every entry?", "Consent is given for one entry, not for the full journal.")])
