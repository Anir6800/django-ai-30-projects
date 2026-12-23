import kit
from text import K


def code(o):
    o = K.ops(o)
    kit.api_setup(o)
    o.write("interview/api/serializers.py", '''
from rest_framework import serializers

from interview.models import Answer, Interview, Question


class QuestionSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="role.name")

    class Meta:
        model = Question
        fields = ["id", "role", "level", "text", "key_points"]


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ["number", "question_text", "text", "score", "found", "missed", "words", "fillers"]


class InterviewSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="role.name")
    answers = AnswerSerializer(many=True)

    class Meta:
        model = Interview
        fields = ["id", "role", "score", "feedback", "feedback_source", "finished_at", "answers"]


class CheckAnswerSerializer(serializers.Serializer):
    question = serializers.PrimaryKeyRelatedField(queryset=Question.objects.none())
    text = serializers.CharField(max_length=3000)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the questions they can see.
        user = self.context["request"].user
        self.fields["question"].queryset = Question.objects.visible_to(user)
''')
    o.write("interview/api/views.py", '''
from rest_framework import mixins, viewsets
from rest_framework.response import Response

from interview.models import Question
from interview.services.scorer import score_answer

from .serializers import CheckAnswerSerializer, InterviewSerializer, QuestionSerializer


class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = QuestionSerializer

    def get_queryset(self):
        return Question.objects.visible_to(self.request.user).select_related("role")


class InterviewViewSet(mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = InterviewSerializer

    def get_queryset(self):
        interviews = self.request.user.interviews.filter(finished_at__isnull=False)
        return interviews.select_related("role").prefetch_related("answers")


class CheckAnswerViewSet(viewsets.GenericViewSet):
    """POST a question number and an answer. Returns the marks without saving."""
    serializer_class = CheckAnswerSerializer

    def list(self, request):
        return Response({"help": "Send question and text with POST."})

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]
        return Response(score_answer(serializer.validated_data["text"], question.key_points))
''')
    o.write("interview/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("questions", views.QuestionViewSet, basename="api-question")
router.register("interviews", views.InterviewViewSet, basename="api-interview")
router.register("check-answer", views.CheckAnswerViewSet, basename="api-check")

urlpatterns = router.urls
''')


LESSON = K.lesson(kit.L18,
    code=[("interview/api/serializers.py", "class QuestionSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "`source` shows the role's name, not its number."]),
          ("interview/api/views.py", "    def create", 5, "Mark one answer", ["Wrong input gives a clear `400` error.", "It uses the same `score_answer` as the web page."]),
          ("interview/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/questions/` returns questions as JSON", "Sending a question number and text to `/api/check-answer/` returns the marks", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use a question number from `/api/questions/`.")],
    task=["Install Django REST Framework.", "Create read-only APIs for questions and finished interviews.", "Create an API that marks one answer.", "Allow only logged-in users."],
    done=["/api/questions/ shows JSON after login", "A POST to /api/check-answer/ returns a score"])
