"""Finds parking areas near a point on the map."""
from parking.models import ParkingArea

from .distance import distance_km


def find_areas(lat, lng, max_km, vehicle):
    results = []
    for area in ParkingArea.objects.filter(slots__vehicle=vehicle).distinct():
        km = distance_km(lat, lng, area.lat, area.lng)
        if km <= max_km:
            slots = area.slots.filter(vehicle=vehicle).count()
            results.append({"area": area, "km": round(km, 1), "slots": slots})
    return sorted(results, key=lambda result: result["km"])


def results_map(lat, lng, results):
    """One pin for each parking area, with the number of slots."""
    markers = [
        {"lat": result["area"].lat, "lng": result["area"].lng, "label": str(result["slots"]),
         "title": result["area"].name, "text": f"{result['slots']} slots, {result['km']} km away"}
        for result in results
    ]
    return {"center": [lat, lng], "zoom": 13, "markers": markers, "pick": ["id_lat", "id_lng"]}
