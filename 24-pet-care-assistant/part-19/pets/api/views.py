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
