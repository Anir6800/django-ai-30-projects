from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from parking.models import ParkingArea
from parking.services.availability import book
from parking.services.nearby import find_areas

from .serializers import AreaSerializer, BookingSerializer, FreeSerializer, NewBookingSerializer


class AreaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ParkingArea.objects.all()
    serializer_class = AreaSerializer

    @action(detail=False)
    def free(self, request):
        """GET /api/areas/free/?lat=23&lng=72.5&vehicle=car&start=2030-01-31T10:00&hours=2"""
        search = FreeSerializer(data=request.query_params)
        search.is_valid(raise_exception=True)
        return Response([
            {"area": AreaSerializer(result["area"]).data,
             "km": result["km"], "free": result["free"]}
            for result in find_areas(**search.validated_data)
        ])


class BookingViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return self.request.user.bookings.select_related("slot__area")

    def get_serializer_class(self):
        return NewBookingSerializer if self.action == "create" else BookingSerializer

    def create(self, request):
        new = NewBookingSerializer(data=request.data)
        new.is_valid(raise_exception=True)
        booking = book(request.user, **new.validated_data)
        if booking is None:
            return Response({"detail": "No slot is free."}, status=status.HTTP_409_CONFLICT)
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
