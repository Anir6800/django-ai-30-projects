"""Finds donors who can help: right blood group, enough rest, and near the hospital."""
from datetime import timedelta

from .distance import distance_km

MAX_KM = 25

# Patient's group -> groups that can give red blood cells.
CAN_RECEIVE = {
    "O-": ["O-"],
    "O+": ["O+", "O-"],
    "A-": ["A-", "O-"],
    "A+": ["A+", "A-", "O+", "O-"],
    "B-": ["B-", "O-"],
    "B+": ["B+", "B-", "O+", "O-"],
    "AB-": ["AB-", "A-", "B-", "O-"],
    "AB+": ["AB+", "AB-", "A+", "A-", "B+", "B-", "O+", "O-"],
}


def ready_on(donor):
    """The first day this donor may give blood again."""
    if donor.last_donation is None:
        return None
    return donor.last_donation + timedelta(days=donor.gap_days)


def can_donate_by(donor, day):
    ready = ready_on(donor)
    return ready is None or ready <= day


def find_donors(need, donors):
    matches = []
    for donor in donors.filter(blood_group__in=CAN_RECEIVE[need.blood_group]):
        km = distance_km(need.lat, need.lng, donor.area.lat, donor.area.lng)
        if km <= MAX_KM and can_donate_by(donor, need.needed_by):
            matches.append({
                "donor": donor, "km": round(km, 1),
                "same_group": donor.blood_group == need.blood_group,
            })
    # Same group first, then the nearest. This saves O- blood for people who need it.
    matches.sort(key=lambda match: (not match["same_group"], match["km"]))
    return matches


def match_map(need, matches):
    """One pin for each area, with the number of donors there."""
    areas = {}
    for match in matches:
        areas.setdefault(match["donor"].area, []).append(match["donor"])
    markers = [{"lat": need.lat, "lng": need.lng, "kind": "me", "label": "H",
                "title": need.hospital, "text": "Hospital"}]
    for area, donors in areas.items():
        groups = ", ".join(donor.blood_group for donor in donors)
        markers.append({"lat": area.lat, "lng": area.lng, "label": str(len(donors)),
                        "title": area.name, "text": f"Donors: {groups}"})
    return {"center": [need.lat, need.lng], "zoom": 12, "markers": markers}
