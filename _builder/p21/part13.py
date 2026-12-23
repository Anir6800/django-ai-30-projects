import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "donors/views.py"
    o.write("donors/services/__init__.py", "")
    o.write("donors/services/distance.py", kit.DISTANCE)
    o.write("donors/services/matching.py", '''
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
''')
    o.replace(V, "import Area, Donor, Need\n", "import Area, Donor, Need\nfrom .services.matching import find_donors, match_map\n")
    o.replace(V, '''    return render(request, "donors/need_detail.html", {"need": need})
''', '''    donors = Donor.objects.visible_to(request.user).filter(available=True)
    donors = donors.exclude(owner=request.user).select_related("area")
    matches = find_donors(need, donors)
    context = {"need": need, "matches": matches, "map_data": match_map(need, matches)}
    return render(request, "donors/need_detail.html", context)
''')
    o.replace("@T@need_detail.html", '''{% include "donors/_emergency.html" %}
''', '''{% include "donors/_emergency.html" %}
<div class="row g-3">
  <div class="col-lg-6">
    <h2 class="h5">{{ matches|length }} matching donor{{ matches|length|pluralize }}</h2>
    {% include "donors/_matches.html" %}
  </div>
  <div class="col-lg-6">
    {% include "donors/_map.html" %}
    <p class="small text-secondary mt-2">
      H is the hospital. Numbers show how many donors live in an area. Pins are area centres, not homes.
    </p>
  </div>
</div>
''')
    o.write("@T@_matches.html", '''
<div class="list-group">
  {% for match in matches %}
  <div class="list-group-item d-flex align-items-center gap-3">
    <span class="blood">{{ match.donor.blood_group }}</span>
    <div class="flex-grow-1">
      <strong>{{ match.donor.short_name }}</strong>
      {% if match.same_group %}<span class="badge text-bg-success">Same group</span>{% endif %}
      <div class="small text-secondary">{{ match.donor.area.name }}, about {{ match.km }} km</div>
    </div>
  </div>
  {% empty %}
  <p>No matching donor within 25 km. Please contact the blood bank.</p>
  {% endfor %}
</div>
''')

LESSON = k.t(dict(
    title="Main logic: find matching donors",
    goal="Find donors with a compatible blood group, enough rest since the last donation, and a short distance.",
    outcomes=["Use a dictionary as a lookup table", "Calculate with dates", "Sort by two rules"],
    analogy="Choosing a donor is like choosing a cricket player for today. The player must have the right skill, must have rested enough, and must be able to reach the ground in time.",
    concepts=[("Compatibility table", "A dictionary that says who can give red blood cells to whom."),
              ("Rest period", "In India the gap is at least 90 days for men and 120 days for women."),
              ("Haversine", "A formula for the distance between two points on a round Earth.")],
    code=[("donors/services/matching.py", "CAN_RECEIVE = {", 10, "Who can give to whom", ["The key is the patient's group.", "O- can give red cells to everyone.", "AB+ can receive red cells from everyone."]),
          ("donors/services/matching.py", "def find_donors", 14, "Three checks and a sort", ["Check the group, the distance and the rest period.", "`False` sorts before `True`, so the same group comes first."]),
          ("donors/services/matching.py", "def ready_on", 5, "Calculate with dates", ["`timedelta` adds days to a date.", "A new donor has no waiting time."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/needs/add/",
    build=["Write `services/distance.py`.", "Write the table and three functions in `services/matching.py`.", "Call `find_donors` in the `need_detail` view.", "Create `_matches.html`.", "Add one pin for each area with `match_map`."],
    expected=["Donors with the same group come first, then the nearest", "Donors who gave blood recently are not in the list", "The map shows the hospital and the number of donors in each area"],
    mistakes=[("`KeyError: 'O'`", "Groups must have + or -, exactly as in the table."),
              ("The wrong direction in the table", "Read it as: this patient can receive from these groups."),
              ("`can't compare datetime.date to NoneType`", "Check for an empty last donation date first.")],
    task=["Write the compatibility table as a dictionary.", "Write a function that checks the rest period.", "Keep only donors within 25 km of the hospital.", "Sort by same group first, then by distance."],
    done=["An O- patient sees only O- donors", "A donor from 20 days ago is not shown"],
    extra="Let the user choose the maximum distance: 10, 25 or 50 km.",
    quiz=[("Which group can give red cells to everyone?", "O negative."),
          ("Why do we show the same group first?", "To save O- blood for patients who can receive nothing else."),
          ("Who makes the final decision about a donor?", "The blood bank, after its own tests.")]))
