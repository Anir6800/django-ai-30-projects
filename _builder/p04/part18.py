import kit
from text import K


def code(o):
    o = K.ops(o)
    kit.api_setup(o)
    o.write("lectures/api/serializers.py", '''
from rest_framework import serializers

from lectures.models import Lecture, NoteSet


class LectureSerializer(serializers.ModelSerializer):
    subject = serializers.CharField(source="subject.name")

    class Meta:
        model = Lecture
        fields = ["id", "title", "subject", "transcript", "transcript_source",
                  "created_at"]


class NoteSetSerializer(serializers.ModelSerializer):
    class Meta:
        model = NoteSet
        fields = ["id", "lecture", "summary", "sections", "questions", "source", "created_at"]
        read_only_fields = ["summary", "sections", "questions", "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the lectures they can see.
        user = self.context["request"].user
        self.fields["lecture"].queryset = Lecture.objects.visible_to(user)

    def validate_lecture(self, lecture):
        if not lecture.transcript:
            raise serializers.ValidationError("This lecture has no transcript yet.")
        return lecture
''')
    o.write("lectures/api/views.py", '''
from rest_framework import mixins, viewsets

from lectures.models import Lecture
from lectures.services.study import create_notes

from .serializers import LectureSerializer, NoteSetSerializer


class LectureViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LectureSerializer

    def get_queryset(self):
        return Lecture.objects.visible_to(self.request.user).select_related("subject")


class NoteSetViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = NoteSetSerializer

    def get_queryset(self):
        return self.request.user.notes.all()

    def perform_create(self, serializer):
        lecture = serializer.validated_data["lecture"]
        serializer.instance = create_notes(self.request.user, lecture)
''')
    o.write("lectures/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("lectures", views.LectureViewSet, basename="api-lecture")
router.register("notes", views.NoteSetViewSet, basename="api-notes")

urlpatterns = router.urls
''')


LESSON = K.lesson(kit.L18,
    code=[("lectures/api/serializers.py", "class LectureSerializer", 7, "Object to JSON", ["`fields` decides what is visible in the API.", "`source` shows the subject's name, not its number."]),
          ("lectures/api/views.py", "class NoteSetViewSet", 10, "List, open, create, delete", ["Only the user's own notes are returned.", "It uses the same `create_notes` as the web page."]),
          ("lectures/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/lectures/` returns lectures as JSON", "Sending a lecture number to `/api/notes/` creates notes", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use a lecture number from `/api/lectures/`.")],
    task=["Install Django REST Framework.", "Create a read-only API for lectures.", "Create an API that makes and saves notes.", "Allow only logged-in users."],
    done=["/api/lectures/ shows JSON after login", "A POST to /api/notes/ creates new notes"])
