"""Finds parking areas near a point on the map."""
from parking.models import ParkingArea

from .availability import free_slots
from .distance import distance_km


def find_areas(lat, lng, max_km, vehicle, start, end):
    results = []
    for area in ParkingArea.objects.filter(slots__vehicle=vehicle).distinct():
        km = distance_km(lat, lng, area.lat, area.lng)
        if km <= max_km:
            slots = area.slots.filter(vehicle=vehicle).count()
            free = free_slots(area, start, end).filter(vehicle=vehicle).count()
            results.append({"area": area, "km": round(km, 1), "slots": slots, "free": free})
    # Full areas go to the end. The others are sorted by distance.
    return sorted(results, key=lambda result: (result["free"] == 0, result["km"]))


def results_map(lat, lng, results):
    """One pin for each parking area, with the number of free slots."""
    markers = [
        {"lat": result["area"].lat, "lng": result["area"].lng, "label": str(result["free"]),
         "title": result["area"].name, "kind": "" if result["free"] else "soft",
         "text": f"{result['free']} of {result['slots']} slots are free"}
        for result in results
    ]
    return {"center": [lat, lng], "zoom": 13, "markers": markers, "pick": ["id_lat", "id_lng"]}
