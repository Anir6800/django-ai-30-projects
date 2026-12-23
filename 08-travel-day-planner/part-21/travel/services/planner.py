"""Builds a day plan: always go to the place you can start visiting first."""
from .distance import distance_km

SPEED_KMPH = 20  # normal city traffic
FARE_PER_KM = 15  # a simple auto-rickshaw estimate in rupees


def to_minutes(clock):
    return clock.hour * 60 + clock.minute


def to_text(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def visit(place, here, now):
    """What happens if we go from here to this place now?"""
    km = distance_km(here[0], here[1], place.lat, place.lng)
    arrive = now + round(km / SPEED_KMPH * 60)
    enter = max(arrive, to_minutes(place.opens))  # wait if it is still closed
    fare = round(km * FARE_PER_KM)
    return {"place": place, "km": km, "arrive": arrive, "enter": enter,
            "leave": enter + place.visit_minutes, "fare": fare, "cost": fare + place.ticket}


def problem(stop, money, end):
    """Returns the reason why a stop is not possible, or an empty text."""
    if stop["leave"] > to_minutes(stop["place"].closes):
        return "It closes before you can finish the visit"
    if stop["leave"] > end:
        return "Not enough time left"
    if stop["cost"] > money:
        return "Not enough money left"
    return ""


def plan_day(places, start, budget, start_time, end_time):
    here, now, money, end = start, to_minutes(start_time), budget, to_minutes(end_time)
    left, stops = list(places), []
    while True:
        options = [visit(place, here, now) for place in left]
        possible = [stop for stop in options if not problem(stop, money, end)]
        if not possible:
            break
        best = min(possible, key=lambda stop: (stop["enter"], stop["km"]))
        stops.append(best)
        left.remove(best["place"])
        here, now = (best["place"].lat, best["place"].lng), best["leave"]
        money -= best["cost"]
    return summary(stops, options, money, budget, end)


def follow_order(trip, places):
    """Walks through the places in this order. A stop that breaks a limit is left out."""
    here, now = (trip.start_lat, trip.start_lng), to_minutes(trip.start_time)
    money, end = trip.budget, to_minutes(trip.end_time)
    stops, skipped = [], []
    for place in places:
        stop = visit(place, here, now)
        reason = problem(stop, money, end)
        if reason:
            skipped.append({"name": place.name, "reason": reason})
            continue
        stops.append(stop)
        here, now = (place.lat, place.lng), stop["leave"]
        money -= stop["cost"]
    return {**summary(stops, [], money, trip.budget, end), "skipped": skipped}


def summary(stops, not_visited, money, budget, end):
    return {
        "stops": [describe(stop) for stop in stops],
        "skipped": [{"name": stop["place"].name, "reason": problem(stop, money, end)}
                    for stop in not_visited],
        "total_cost": budget - money,
        "total_km": round(sum(stop["km"] for stop in stops), 1),
    }


def describe(stop):
    """Plain numbers and text, ready for a page, a map or JSON."""
    place = stop["place"]
    return {
        "name": place.name, "interest": place.get_interest_display(),
        "lat": place.lat, "lng": place.lng, "km": round(stop["km"], 1),
        "enter": to_text(stop["enter"]), "leave": to_text(stop["leave"]),
        "wait": stop["enter"] - stop["arrive"], "ticket": place.ticket, "fare": stop["fare"],
        "why": getattr(place, "why", "The first place you can enter from here"),
    }


def plan_trip(trip):
    start = (trip.start_lat, trip.start_lng)
    return plan_day(trip.places(), start, trip.budget, trip.start_time, trip.end_time)
