# Part 13: Main logic: find matching donors

**Project:** Blood Donor Finder | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find donors with a compatible blood group, enough rest since the last donation, and a short distance.

After this part you can:

- Use a dictionary as a lookup table
- Calculate with dates
- Sort by two rules

## The idea in simple words

Choosing a donor is like choosing a cricket player for today. The player must have the right skill, must have rested enough, and must be able to reach the ground in time.

- **Compatibility table:** A dictionary that says who can give red blood cells to whom.
- **Rest period:** In India the gap is at least 90 days for men and 120 days for women.
- **Haversine:** A formula for the distance between two points on a round Earth.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/needs/add/ in your browser.

## Build it yourself, step by step

1. Write `services/distance.py`.
2. Write the table and three functions in `services/matching.py`.
3. Call `find_donors` in the `need_detail` view.
4. Create `_matches.html`.
5. Add one pin for each area with `match_map`.

## Files in this part

| File | Status |
|---|---|
| `donors/services/__init__.py` | new |
| `donors/services/distance.py` | new |
| `donors/services/matching.py` | new |
| `donors/templates/donors/_matches.html` | new |
| `donors/templates/donors/need_detail.html` | changed |
| `donors/views.py` | changed |

## Code explained

### Who can give to whom

`donors/services/matching.py`

```python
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
```

- The key is the patient's group.
- O- can give red cells to everyone.
- AB+ can receive red cells from everyone.

### Three checks and a sort

`donors/services/matching.py`

```python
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
```

- Check the group, the distance and the rest period.
- `False` sorts before `True`, so the same group comes first.

### Calculate with dates

`donors/services/matching.py`

```python
def ready_on(donor):
    """The first day this donor may give blood again."""
    if donor.last_donation is None:
        return None
    return donor.last_donation + timedelta(days=donor.gap_days)
```

- `timedelta` adds days to a date.
- A new donor has no waiting time.

## Expected output

- Donors with the same group come first, then the nearest
- Donors who gave blood recently are not in the list
- The map shows the hospital and the number of donors in each area

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `KeyError: 'O'` | Groups must have + or -, exactly as in the table. |
| The wrong direction in the table | Read it as: this patient can receive from these groups. |
| `can't compare datetime.date to NoneType` | Check for an empty last donation date first. |

## Quick quiz

1. Which group can give red cells to everyone?

   <details><summary>Answer</summary>O negative.</details>

2. Why do we show the same group first?

   <details><summary>Answer</summary>To save O- blood for patients who can receive nothing else.</details>

3. Who makes the final decision about a donor?

   <details><summary>Answer</summary>The blood bank, after its own tests.</details>

---

Next: [Part 14](../part-14/README.md)
