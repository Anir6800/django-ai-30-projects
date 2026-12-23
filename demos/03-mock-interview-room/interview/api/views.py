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
