# Part 13: Main logic: free slots and safe booking

**Project:** Smart Parking Slot Finder | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find the slots that are free at the arrival time, and never book one slot for two people.

After this part you can:

- Check if two time periods overlap
- Find free slots with one database query
- Protect a booking with a transaction

## The idea in simple words

Think of a meeting room diary. Before you write your name, you check that nobody else wrote a time that touches yours. And only one person holds the pen.

- **Overlap:** Two periods overlap when each one starts before the other one ends.
- **Transaction:** A group of database steps that are all saved, or not saved at all.
- **Lock:** Others must wait until we finish, so two people cannot take the last slot.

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

Open http://127.0.0.1:8000/find/ in your browser.

## Build it yourself, step by step

1. Create the `Booking` model and migrate.
2. Write `services/availability.py`.
3. Add date, time and hours to the search form.
4. Show free slots in the list and on the map.
5. Create the booking form and the ticket page.
6. Add sample bookings to `seed_demo.py`.

## Files in this part

| File | Status |
|---|---|
| `parking/admin.py` | changed |
| `parking/forms.py` | changed |
| `parking/management/commands/seed_demo.py` | changed |
| `parking/migrations/0003_booking.py` | new |
| `parking/models.py` | changed |
| `parking/services/availability.py` | new |
| `parking/services/nearby.py` | changed |
| `parking/static/parking/style.css` | changed |
| `parking/templates/parking/area_detail.html` | changed |
| `parking/templates/parking/booking_detail.html` | new |
| `parking/templates/parking/booking_form.html` | new |
| `parking/templates/parking/find.html` | changed |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### The overlap rule

`parking/services/availability.py`

```python
def overlaps(start1, end1, start2, end2):
    """10-12 and 11-13 overlap. 10-12 and 12-13 do not: the slot is free again at 12."""
    return start1 < end2 and start2 < end1
```

- 10-12 and 11-13 overlap.
- 10-12 and 12-13 do not overlap.

### Free slots from the database

`parking/services/availability.py`

```python
def active_bookings(area, start, end):
    """The overlap rule again, but now the database does the work."""
    return Booking.objects.filter(slot__area=area, start__lt=end, end__gt=start)


def free_slots(area, start, end):
    taken = active_bookings(area, start, end).values("slot")
    return area.slots.exclude(pk__in=taken)
```

- First we find the bookings that touch our time.
- `exclude` removes their slots. The rest are free.

### Book one slot safely

`parking/services/availability.py`

```python
def book(user, area, vehicle, start, end, vehicle_number):
    """Books the first free slot, or returns None when the area is full."""
    with transaction.atomic():
        # A lock: the next booking for this area waits until we are finished.
        ParkingArea.objects.select_for_update().get(pk=area.pk)
        slot = free_slots(area, start, end).filter(vehicle=vehicle).first()
        if slot is None:
            return None
        hours = round((end - start) / HOUR)
        return Booking.objects.create(
            user=user, slot=slot, start=start, end=end,
            vehicle_number=vehicle_number, price=hours * area.price_per_hour,
        )
```

- `select_for_update` locks the area on big databases such as PostgreSQL.
- SQLite ignores this lock, but it lets only one booking write at a time.
- No free slot means the function returns `None`.

## Expected output

- The list shows, for example, `3 of 6 free`
- Search for tomorrow at 11:00: Old Market Parking is full for cars
- After booking, a ticket shows your slot, time and price

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| A slot is taken at 12:00 after a 10-12 booking | Use `<`, not `<=`. The slot is free again at 12:00. |
| `can't compare offset-naive and offset-aware datetimes` | Use `timezone.make_aware` for dates from a form. |
| No sample bookings are visible | Run `python manage.py seed_demo` again. |

## Quick quiz

1. Do 9-11 and 11-13 overlap?

   <details><summary>Answer</summary>No. The first one ends when the second one starts.</details>

2. What does book return when the area is full?

   <details><summary>Answer</summary>None.</details>

3. Why do we need a lock?

   <details><summary>Answer</summary>So two people cannot take the last slot at the same moment.</details>

---

Next: [Part 14](../part-14/README.md)
