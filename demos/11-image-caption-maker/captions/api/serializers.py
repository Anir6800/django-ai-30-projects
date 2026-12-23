from rest_framework import serializers

from captions.models import Post, Suggestion, Topic


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ["id", "name", "hashtags"]


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ["id", "title", "topic", "mood", "caption", "hashtags", "created_at"]


class SuggestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Suggestion
        fields = ["id", "post", "mood", "facts", "captions", "hashtags", "source", "created_at"]
        read_only_fields = ["mood", "facts", "captions", "hashtags", "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only their own posts that have a photo.
        user = self.context["request"].user
        self.fields["post"].queryset = Post.objects.filter(owner=user).exclude(photo="")
