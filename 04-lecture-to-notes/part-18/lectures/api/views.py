from rest_framework import mixins, viewsets

from lectures.models import Lecture
from lectures.services.study import create_notes

from .serializers import LectureSerializer, NoteSetSerializer


class LectureViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LectureSerializer

    def get_queryset(self):
        return Lecture.objects.visible_to(self.request.user).select_related("subject")


class NoteSetViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = NoteSetSerializer

    def get_queryset(self):
        return self.request.user.notes.all()

    def perform_create(self, serializer):
        lecture = serializer.validated_data["lecture"]
        serializer.instance = create_notes(self.request.user, lecture)
