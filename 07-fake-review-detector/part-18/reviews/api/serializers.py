from rest_framework import serializers

from reviews.models import Review, Check


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["id", "product", "rating", "text", "created_at"]


class CheckSerializer(serializers.ModelSerializer):
    class Meta:
        model = Check
        fields = ["id", "review", "score", "rule_score", "model_score", "signs",
                  "opinion", "opinion_source", "created_at"]
        read_only_fields = ["score", "rule_score", "model_score", "signs", "opinion",
                            "opinion_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only the reviews they can see.
        self.fields["review"].queryset = Review.objects.visible_to(user)
