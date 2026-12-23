import kit
from text import K


def code(o):
    o = K.ops(o)
    kit.api_setup(o)
    o.write("news/api/serializers.py", '''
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
''')
    o.write("news/api/views.py", '''
from rest_framework import mixins, viewsets

from news.models import Article
from news.services.reports import create_report

from .serializers import ArticleSerializer, ReportSerializer


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        return Article.objects.visible_to(self.request.user).select_related("category")


class ReportViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                    viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return self.request.user.reports.all()

    def perform_create(self, serializer):
        data = serializer.validated_data
        serializer.instance = create_report(self.request.user, **data)
''')
    o.write("news/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("articles", views.ArticleViewSet, basename="api-article")
router.register("reports", views.ReportViewSet, basename="api-report")

urlpatterns = router.urls
''')


LESSON = K.lesson(kit.L18,
    code=[("news/api/serializers.py", "class ReportSerializer", 4, "Object to JSON", ["`signs` gives each word with its reason.", "`note` sends our warning to other apps too."]),
          ("news/api/views.py", "class ReportViewSet", 10, "List, open, create, delete", ["Only the user's own reports are returned.", "It uses the same `create_report` as the web page."]),
          ("news/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/articles/` returns articles as JSON", "Sending an article number to `/api/reports/` makes a report", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use an article number from `/api/articles/`.")],
    task=["Install Django REST Framework.", "Create a read-only API for articles.", "Create an API that checks a story and saves the report.", "Allow only logged-in users."],
    done=["/api/articles/ shows JSON after login", "A POST to /api/reports/ creates a report"])
