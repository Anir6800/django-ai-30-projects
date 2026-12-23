from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from journal.models import Activity
from journal.services.ai import HelpFirst
from journal.services.data import save_reflection

from .serializers import ActivitySerializer, EntrySerializer, ReflectionSerializer

HELP = {
    "help": "Please talk to someone now. You do not have to carry this alone.",
    "tele_manas": "14416", "emergency": "112",
}


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Activity.objects.all()
    serializer_class = ActivitySerializer


class EntryViewSet(viewsets.ModelViewSet):
    serializer_class = EntrySerializer

    def get_queryset(self):
        return self.request.user.entries.prefetch_related("reflections")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def reflect(self, request, pk=None):
        """Send {"allow_ai": true} only after the user said yes for this entry."""
        try:
            reflection = save_reflection(
                self.get_object(), request.data.get("allow_ai") is True)
        except HelpFirst:
            return Response(HELP)
        return Response(ReflectionSerializer(reflection).data, status=201)
