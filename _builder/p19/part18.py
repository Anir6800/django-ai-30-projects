import kit
from text import K


def code(o):
    o = K.ops(o)
    kit.api_setup(o)
    o.write("docs/api/serializers.py", '''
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
''')
    o.write("docs/api/views.py", '''
from rest_framework import mixins, viewsets

from docs.models import Document
from docs.services.history import create_summary

from .serializers import DocumentSerializer, SummarySerializer


class DocumentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DocumentSerializer

    def get_queryset(self):
        return Document.objects.visible_to(self.request.user).select_related("category")


class SummaryViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = SummarySerializer

    def get_queryset(self):
        return self.request.user.summaries.all()

    def perform_create(self, serializer):
        data = serializer.validated_data
        serializer.instance = create_summary(self.request.user, **data)
''')
    o.write("docs/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("documents", views.DocumentViewSet, basename="api-document")
router.register("summaries", views.SummaryViewSet, basename="api-summary")

urlpatterns = router.urls
''')


LESSON = K.lesson(kit.L18,
    code=[("docs/api/serializers.py", "class SummarySerializer", 3, "Check the incoming data", ["Only short, medium or long is accepted.", "`use_ai` is false unless the user asks for it."]),
          ("docs/api/views.py", "class SummaryViewSet", 10, "List, open, create, delete", ["Only the user's own summaries are returned.", "It uses the same `create_summary` as the web page."]),
          ("docs/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/documents/` returns documents as JSON", "Sending a document number to `/api/summaries/` makes a summary", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use a document number from `/api/documents/`.")],
    task=["Install Django REST Framework.", "Create a read-only API for documents.", "Create an API that makes and saves summaries.", "Allow only logged-in users."],
    done=["/api/documents/ shows JSON after login", "A POST to /api/summaries/ creates a summary"])
