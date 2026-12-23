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
