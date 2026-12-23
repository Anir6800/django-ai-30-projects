from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from services_app.models import Provider
from services_app.services.booking import first_status
from services_app.services.nearby import find_nearby

from .serializers import BookingSerializer, NearbySerializer, ProviderSerializer


class ProviderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Provider.objects.select_related("area").prefetch_related("reviews")
    serializer_class = ProviderSerializer

    @action(detail=False)
    def nearby(self, request):
        """GET /api/providers/nearby/?lat=23.03&lng=72.56"""
        search = NearbySerializer(data=request.query_params)
        search.is_valid(raise_exception=True)
        return Response([
            {"provider": ProviderSerializer(result["provider"]).data,
             "km": result["km"], "score": result["score"]}
            for result in find_nearby(**search.validated_data)
        ])


class BookingViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return self.request.user.bookings.select_related("provider")

    def perform_create(self, serializer):
        provider = serializer.validated_data["provider"]
        serializer.save(customer=self.request.user, status=first_status(provider))
