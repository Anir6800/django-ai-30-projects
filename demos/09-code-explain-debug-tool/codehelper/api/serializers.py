from rest_framework import serializers

from codehelper.models import Snippet, Report


class SnippetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Snippet
        fields = ["id", "title", "goal", "code", "created_at"]


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ["id", "snippet", "code", "score", "problems", "explanation", "source",
                  "created_at"]
        read_only_fields = ["code", "score", "problems", "explanation", "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only the snippets they can see.
        self.fields["snippet"].queryset = Snippet.objects.visible_to(user)
