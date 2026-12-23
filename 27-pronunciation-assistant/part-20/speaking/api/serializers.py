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
