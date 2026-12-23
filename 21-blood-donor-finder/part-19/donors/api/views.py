from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from donors.models import Area, ContactRequest, Donor
from donors.services.contact import matches_for

from .serializers import (
    AreaSerializer, ContactRequestSerializer, DonorSerializer, NeedSerializer,
)


class AreaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Area.objects.all()
    serializer_class = AreaSerializer


class DonorViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DonorSerializer

    def get_queryset(self):
        return Donor.objects.visible_to(self.request.user).select_related("area")


class NeedViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = NeedSerializer

    def get_queryset(self):
        return self.request.user.needs.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True)
    def matches(self, request, pk=None):
        """GET /api/needs/1/matches/"""
        return Response([
            {"donor": DonorSerializer(match["donor"]).data, "km": match["km"]}
            for match in matches_for(self.get_object())
        ])


class ContactRequestViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ContactRequestSerializer

    def get_queryset(self):
        sent = ContactRequest.objects.filter(need__owner=self.request.user)
        return sent.select_related("donor__area")
