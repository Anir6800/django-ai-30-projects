def code(o):
    o.append("requirements.txt", "djangorestframework>=3.16\n")
    o.replace("config/settings.py", "    'analyzer',\n", "    'rest_framework',\n    'analyzer',\n")
    o.append("config/settings.py", '''
# REST API settings
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.UserRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'user': '60/min'},
}
''')
    o.write("analyzer/api/__init__.py", "")
    o.write("analyzer/api/serializers.py", '''
from rest_framework import serializers

from analyzer.models import Analysis, JobDescription, Resume, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category"]


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = ["id", "title", "company", "description", "created_at"]


class AnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Analysis
        fields = ["id", "resume", "job", "score", "matched", "missing", "extra",
                  "advice", "advice_source", "created_at"]
        read_only_fields = ["score", "matched", "missing", "extra", "advice", "advice_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only their own resumes and the jobs they can see.
        self.fields["resume"].queryset = Resume.objects.filter(owner=user)
        self.fields["job"].queryset = JobDescription.objects.visible_to(user)
''')
    o.write("analyzer/api/views.py", '''
from rest_framework import mixins, viewsets

from analyzer.models import JobDescription, Skill
from analyzer.services.analysis import run_analysis

from .serializers import AnalysisSerializer, JobSerializer, SkillSerializer


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class JobViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobSerializer

    def get_queryset(self):
        return JobDescription.objects.visible_to(self.request.user)


class AnalysisViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                      viewsets.ReadOnlyModelViewSet):
    serializer_class = AnalysisSerializer

    def get_queryset(self):
        return self.request.user.analyses.all()

    def perform_create(self, serializer):
        serializer.instance = run_analysis(self.request.user, **serializer.validated_data)
''')
    o.write("analyzer/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("jobs", views.JobViewSet, basename="api-job")
router.register("analyses", views.AnalysisViewSet, basename="api-analysis")

urlpatterns = router.urls
''')
    o.replace("config/urls.py", '''    path("accounts/",''', '''    path("api/", include("analyzer.api.urls")),
    path("accounts/",''')

LESSON = dict(
    title="Build a REST API",
    goal="Offer the same features as JSON, so a mobile app or another website can use them.",
    outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
              ("Serializer", "Changes a Python object into JSON and checks incoming data."),
              ("ViewSet", "One class that gives list, detail, create and delete.")],
    code=[("analyzer/api/serializers.py", "class JobSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("analyzer/api/views.py", "class AnalysisViewSet", 10, "List, open, create, delete", ["Only the user's own results are returned.", "It uses the same `run_analysis` as the web page."]),
          ("analyzer/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/api/ (login first)",
    build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `analyzer/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
    expected=["`/api/jobs/` returns jobs as JSON", "Sending a resume and job number to `/api/analyses/` creates a result", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use the number of your own resume.")],
    task=["Install Django REST Framework.", "Create read-only APIs for skills and jobs.", "Create an API that runs and saves an analysis.", "Allow only logged-in users."],
    done=["/api/jobs/ shows JSON after login", "A POST to /api/analyses/ creates a new result"],
    extra="Add token login, so the API can be tested from Postman.",
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse run_analysis in the API?", "One place for the logic means fewer bugs.")])
