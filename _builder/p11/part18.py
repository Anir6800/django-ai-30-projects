from common import api_settings, lesson18
from text import P

def code(o):
    api_settings(o, P)
    o.write("captions/api/serializers.py", '''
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
''')
    o.write("captions/api/views.py", '''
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
''')
    o.write("captions/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("topics", views.TopicViewSet)
router.register("posts", views.PostViewSet, basename="api-post")
router.register("suggestions", views.SuggestionViewSet, basename="api-suggestion")

urlpatterns = router.urls
''')

LESSON = lesson18(P, None,
    [("captions/api/serializers.py", "class PostSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
     ("captions/api/views.py", "class SuggestionViewSet", 9, "List, open, create, delete", ["Only the user's own results are returned.", "It uses the same `make_suggestion` as the web page."]),
     ("captions/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    ["`/api/posts/` returns posts as JSON", "Sending a post number to `/api/suggestions/` creates three captions", "Guests get `403 Forbidden`"],
    ["Install Django REST Framework.", "Create read-only APIs for topics and posts.", "Create an API that makes and saves suggestions.", "Allow only logged-in users."],
    ["/api/posts/ shows JSON after login", "A POST to /api/suggestions/ creates a new result"])
