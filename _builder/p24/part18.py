import kit
from text import k

def code(o):
    kit.api(k.ops(o), '''
from django.utils import timezone
from rest_framework import serializers

from pets.models import Pet, Reminder


class PetSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()

    class Meta:
        model = Pet
        fields = ["id", "name", "species", "breed", "birth_date", "age", "weight", "notes"]

    def validate_birth_date(self, birth_date):
        if birth_date > timezone.localdate():
            raise serializers.ValidationError("The birthday cannot be in the future.")
        return birth_date

    def validate_weight(self, weight):
        if not 0 < weight <= 120:
            raise serializers.ValidationError("The weight must be more than 0 and at most 120 kg.")
        return weight


class ReminderSerializer(serializers.ModelSerializer):
    group = serializers.ReadOnlyField()

    class Meta:
        model = Reminder
        fields = ["id", "pet", "kind", "title", "due_at", "repeat", "group"]

    def validate_pet(self, pet):
        # Without this check, a user could add reminders to a pet of another person.
        if pet.owner != self.context["request"].user:
            raise serializers.ValidationError("This is not your pet.")
        return pet
''', '''
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from pets.models import Reminder
from pets.services.schedule import complete

from .serializers import PetSerializer, ReminderSerializer


class PetViewSet(viewsets.ModelViewSet):
    serializer_class = PetSerializer

    def get_queryset(self):
        return self.request.user.pets.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ReminderViewSet(viewsets.ModelViewSet):
    serializer_class = ReminderSerializer
    http_method_names = ["get", "post", "delete"]

    def get_queryset(self):
        return Reminder.objects.filter(pet__owner=self.request.user, done=False)

    @action(detail=True, methods=["post"])
    def done(self, request, pk=None):
        """POST /api/reminders/5/done/"""
        reminder = self.get_object()
        complete(reminder, timezone.now())
        next_time = None if reminder.done else reminder.due_at
        return Response({"finished": reminder.done, "next": next_time})
''', [("pets", "PetViewSet"), ("reminders", "ReminderViewSet")])

LESSON = k.t(kit.lesson18(
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("pets/api/serializers.py", "class ReminderSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "`group` is Overdue, Today, Next 7 days or Later."]),
          ("pets/api/serializers.py", "def validate_pet", 5, "Is it your pet?", ["The number of the pet comes from outside, so we must check it.", "The error becomes a `400` answer."]),
          ("pets/api/views.py", "    @action(detail=True", 7, "Mark as done with the API", ["`get_object` finds only the user's own reminders.", "It uses the same `complete` function as the web page."])],
    expected=["`/api/pets/` returns only your own pets as JSON", "`/api/reminders/` shows the group of each reminder", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("The list is empty", "Sample pets are not in the API. Add your own pet first.")],
    task=["Install Django REST Framework.", "Create an API for the user's own pets.", "Add an API for reminders with a done action.", "Allow only logged-in users."],
    done=["/api/pets/ shows JSON after login", "A POST to /api/reminders/ID/done/ moves the date"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why must the API check the owner of the pet?", "A user could send the number of another person's pet.")]))
