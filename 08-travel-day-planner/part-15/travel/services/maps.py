"""Prepares the data that map.js needs."""


def city_center(places):
    """The average position of all places in the city."""
    count = len(places)
    return [sum(p.lat for p in places) / count, sum(p.lng for p in places) / count]


def place_marker(place, label=""):
    ticket = f"Rs {place.ticket}" if place.ticket else "Free"
    return {
        "lat": place.lat, "lng": place.lng, "label": str(label),
        "title": place.name, "text": f"{place.get_interest_display()} | {ticket}",
    }


def route_map(trip, stops):
    """The start point and all stops in order, joined by a line."""
    start = {"lat": trip.start_lat, "lng": trip.start_lng, "label": "Start",
             "kind": "me", "title": "Start of your day", "text": ""}
    markers = [start]
    for number, stop in enumerate(stops, start=1):
        markers.append({"lat": stop["lat"], "lng": stop["lng"], "label": str(number),
                        "title": stop["name"], "text": f"{stop['enter']} to {stop['leave']}"})
    return {"center": [trip.start_lat, trip.start_lng], "markers": markers, "line": True}
