from rest_framework import serializers

from news.models import Article, Report


class ArticleSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source="category.name")

    class Meta:
        model = Article
        fields = ["id", "title", "source_name", "category", "text", "created_at"]


class ReportSerializer(serializers.ModelSerializer):
    use_ai = serializers.BooleanField(write_only=True, default=False)
    signs = serializers.ReadOnlyField(source="rows")
    note = serializers.ReadOnlyField(default="This shows language signs, not truth.")

    class Meta:
        model = Report
        fields = ["id", "article", "use_ai", "note", "level", "rate", "signs", "points",
                  "source", "created_at"]
        read_only_fields = ["rate", "points", "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the articles they can see.
        user = self.context["request"].user
        self.fields["article"].queryset = Article.objects.visible_to(user)
