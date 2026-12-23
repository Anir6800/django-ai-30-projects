from rest_framework import serializers

from writer.models import Draft, Rewrite


class DraftSerializer(serializers.ModelSerializer):
    class Meta:
        model = Draft
        fields = ["id", "title", "tone", "text", "created_at"]


class RewriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rewrite
        fields = ["id", "draft", "tone", "original", "text", "changes", "source",
                  "created_at"]
        read_only_fields = ["tone", "original", "text", "changes", "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only the drafts they can see.
        self.fields["draft"].queryset = Draft.objects.visible_to(user)
