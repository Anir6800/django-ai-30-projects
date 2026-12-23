from text import K

def code(o):
    K.api_settings(o)
    o.write("fitness/api/serializers.py", '''
from rest_framework import serializers

from fitness.models import Exercise, Plan, WorkoutLog


class ExerciseSerializer(serializers.ModelSerializer):
    avoid_for = serializers.MultipleChoiceField(choices=Exercise.LIMITS, required=False)
    minutes = serializers.IntegerField(min_value=1, max_value=10)

    class Meta:
        model = Exercise
        fields = ["id", "name", "muscle", "level", "equipment", "minutes",
                  "low_impact", "avoid_for", "how_to"]

    def validate_avoid_for(self, value):
        return sorted(value)  # a set cannot be saved as JSON


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "start", "goal", "week", "tips", "source"]
        read_only_fields = fields


class LogSerializer(serializers.ModelSerializer):
    day = serializers.IntegerField(min_value=0, max_value=6)
    date = serializers.DateField(read_only=True)
    minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = WorkoutLog
        fields = ["day", "effort", "date", "minutes"]
''')
    o.write("fitness/api/views.py", '''
from django.db.models import Q
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from fitness.models import Exercise, Profile
from fitness.services.plans import mark_done, save_plan

from .serializers import ExerciseSerializer, LogSerializer, PlanSerializer


class ExerciseViewSet(viewsets.ModelViewSet):
    serializer_class = ExerciseSerializer

    def get_queryset(self):
        """Read the samples and your own exercises. Change only your own."""
        if self.request.method in SAFE_METHODS:
            return Exercise.objects.visible_to(self.request.user)
        return Exercise.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class PlanViewSet(mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return self.request.user.plans.all()

    def create(self, request):
        """POST without data builds and saves a new week from your profile."""
        if not Profile.objects.filter(user=request.user).exists():
            raise ValidationError("Fill in your profile on the website first.")
        return Response(PlanSerializer(save_plan(request.user)).data, status=201)

    @action(detail=True, methods=["post"], serializer_class=LogSerializer)
    def done(self, request, pk=None):
        serializer = LogSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            log = mark_done(self.get_object(), data["day"], data.get("effort", 2))
        except ValueError as error:
            raise ValidationError(str(error))
        return Response(LogSerializer(log).data)
''')
    o.replace("fitness/api/views.py", "from django.db.models import Q\n", "")
    o.write("fitness/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("exercises", views.ExerciseViewSet, basename="api-exercise")
router.register("plans", views.PlanViewSet, basename="api-plan")

urlpatterns = router.urls
''')

LESSON = K.L18(
    code=[("fitness/api/serializers.py", "class PlanSerializer", 5, "From plan to JSON", ["`week` is already a list, so it becomes JSON directly.", "`read_only_fields` stops changes from outside."]),
          ("fitness/api/views.py", "def get_queryset", 5, "Read more, change less", ["GET shows the samples and your own exercises.", "Edit and delete find only your own."]),
          ("fitness/api/views.py", "def create", 5, "Build a week with POST", ["The same `save_plan` function as on the website.", "Without a profile the answer is a clear error."])],
    expected=["`/api/exercises/` returns exercises as JSON", "`/api/plans/` returns only your own plans", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`400 Bad Request` when building a week", "Fill in your profile first.")],
    task=["Install Django REST Framework.", "Create an API for exercises.", "Create an API that shows and builds plans.", "Allow only logged-in users."],
    done=["/api/plans/ shows JSON after login", "A user cannot open another user's plan"],
    extra="Add a muscle filter to the API, for example /api/exercises/?muscle=legs.")
