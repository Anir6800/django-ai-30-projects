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
