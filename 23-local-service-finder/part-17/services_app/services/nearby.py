"""Finds providers near a point on the map."""
from services_app.models import Provider

from .distance import distance_km
from .ranking import rank


def find_nearby(lat, lng, max_km, category=""):
    providers = Provider.objects.select_related("area", "owner").prefetch_related("reviews")
    if category:
        providers = providers.filter(category=category)
    results = []
    for provider in providers:
        km = distance_km(lat, lng, provider.area.lat, provider.area.lng)
        if km <= max_km:
            results.append({"provider": provider, "km": round(km, 1)})
    return rank(results, max_km)


def area_map(lat, lng, results):
    """One pin for each area, with the number of providers there."""
    areas = {}
    for result in results:
        areas.setdefault(result["provider"].area, []).append(result["provider"])
    markers = [
        {"lat": area.lat, "lng": area.lng, "label": str(len(providers)), "title": area.name,
         "text": ", ".join(provider.name for provider in providers)}
        for area, providers in areas.items()
    ]
    return {"center": [lat, lng], "zoom": 12, "markers": markers, "pick": ["id_lat", "id_lng"]}
