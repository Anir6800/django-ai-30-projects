from rest_framework import serializers

from docs.models import Document, Summary
from docs.services.summary import LENGTHS


class DocumentSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source="category.name")

    class Meta:
        model = Document
        fields = ["id", "title", "category", "text", "created_at"]


class SummarySerializer(serializers.ModelSerializer):
    length = serializers.ChoiceField(choices=list(LENGTHS), default="medium")
    use_ai = serializers.BooleanField(write_only=True, default=False)

    class Meta:
        model = Summary
        fields = ["id", "document", "length", "use_ai", "points", "keywords", "questions",
                  "source", "words_before", "words_after", "shorter", "created_at"]
        read_only_fields = ["points", "keywords", "questions", "source",
                            "words_before", "words_after"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the documents they can see.
        user = self.context["request"].user
        self.fields["document"].queryset = Document.objects.visible_to(user)
