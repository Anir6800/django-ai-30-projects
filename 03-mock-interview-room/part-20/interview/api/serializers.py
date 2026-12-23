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
