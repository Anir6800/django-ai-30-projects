from rest_framework import mixins, viewsets

from captions.models import Post, Suggestion, Topic
from captions.services.suggestions import make_suggestion

from .serializers import PostSerializer, SuggestionSerializer, TopicSerializer


class TopicViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Topic.objects.all()
    serializer_class = TopicSerializer


class PostViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PostSerializer

    def get_queryset(self):
        return Post.objects.visible_to(self.request.user)


class SuggestionViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                        viewsets.ReadOnlyModelViewSet):
    serializer_class = SuggestionSerializer

    def get_queryset(self):
        return Suggestion.objects.filter(post__owner=self.request.user)

    def perform_create(self, serializer):
        serializer.instance = make_suggestion(serializer.validated_data["post"])
