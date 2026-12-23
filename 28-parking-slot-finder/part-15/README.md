# Part 15: Booking history and cancelling

**Project:** Smart Parking Slot Finder | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Show each user's bookings, allow cancelling before the start, and give the owner a list for today.

After this part you can:

- Show history for one user
- Calculate a status from the time
- Give each person only the data they need

## The idea in simple words

It is like a train ticket. You can see all your tickets, and you can cancel before the train leaves, but not after.

- **Calculated status:** Coming, Now and Finished depend on the clock, so we do not save them.
- **Soft delete:** We mark a booking as cancelled and keep the row, so the history stays complete.
- **Need to know:** Only the parking owner sees vehicle numbers, because the owner must check them.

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

Open http://127.0.0.1:8000/bookings/ in your browser.

## Build it yourself, step by step

1. Add the `cancelled` field and migrate.
2. Write `state` and `can_cancel` in the model.
3. Ignore cancelled bookings in `active_bookings`.
4. Create the My bookings page with a Cancel button.
5. Create the Bookings today page for the owner.
6. Stop the owner from deleting an area that has coming bookings.

## Files in this part

| File | Status |
|---|---|
| `parking/admin.py` | changed |
| `parking/migrations/0005_booking_cancelled.py` | new |
| `parking/models.py` | changed |
| `parking/services/availability.py` | changed |
| `parking/templates/parking/area_bookings.html` | new |
| `parking/templates/parking/area_detail.html` | changed |
| `parking/templates/parking/base.html` | changed |
| `parking/templates/parking/booking_detail.html` | changed |
| `parking/templates/parking/booking_list.html` | new |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### Status from the clock

`parking/models.py`

```python
def state(self):
    now = timezone.now()
    if self.cancelled:
        return "Cancelled"
    if now < self.start:
        return "Coming"
    return "Now" if now < self.end else "Finished"
```

- The order of the checks matters.
- Nothing must be updated in the database later.

### Cancelled bookings do not count

`parking/services/availability.py`

```python
def active_bookings(area, start, end):
    """The overlap rule again, but now the database does the work."""
    return Booking.objects.filter(
        slot__area=area, cancelled=False, start__lt=end, end__gt=start)
```

- One new condition makes the slot free again everywhere.
- Search, map and booking all use this function.

### Cancel safely

`parking/views.py`

```python
def booking_cancel(request, pk):
    booking = get_object_or_404(request.user.bookings, pk=pk)
    if booking.can_cancel:
        booking.cancelled = True
        booking.save()
        messages.success(request, "Booking cancelled. The slot is free again.")
    else:
        messages.error(request, "This booking cannot be cancelled now.")
    return redirect("booking_list")
```

- We search only in the user's own bookings.
- The rule is checked again here, not only in the page.

## Expected output

- My bookings shows slot, price and status
- A cancelled slot can be booked again
- Only the owner can open Bookings today

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The slot stays taken after cancelling | Add `cancelled=False` in `active_bookings`. |
| `405 Method Not Allowed` | Cancel needs a POST form, not a link. |
| The status never changes | Do not save it. Calculate it with a `@property`. |

## Quick quiz

1. Why do we keep cancelled bookings?

   <details><summary>Answer</summary>So the history stays complete.</details>

2. Why is the status not saved in the database?

   <details><summary>Answer</summary>It changes with the clock, so we calculate it.</details>

3. Who may see the vehicle numbers?

   <details><summary>Answer</summary>The person who booked and the owner of the parking area.</details>

---

Next: [Part 16](../part-16/README.md)
