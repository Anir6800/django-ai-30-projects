# Part 15: Bookings and honest reviews

**Project:** Local Service Finder | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Send a booking request, follow its status, and allow a review only after the work is completed.

After this part you can:

- Save a booking with a status
- Write rules for who can change what
- Allow only real reviews

## The idea in simple words

A booking is like a parcel. It moves step by step: packed, sent, delivered. You cannot rate the parcel before it reaches you.

- **Status field:** One word that says where the booking is now.
- **Workflow:** The allowed steps and who may take them.
- **Verified review:** A review that belongs to a completed booking, so it cannot be invented.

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

1. Create the `Booking` model and link `Review` to it.
2. Write the rules in `services/booking.py`.
3. Create `BookingForm` and `ReviewForm`.
4. Write the views, URLs and templates.
5. Add Bookings to the menu.
6. Book a sample provider for today, complete it and write a review.

## Files in this part

| File | Status |
|---|---|
| `services_app/admin.py` | changed |
| `services_app/forms.py` | changed |
| `services_app/migrations/0004_booking.py` | new |
| `services_app/models.py` | changed |
| `services_app/services/booking.py` | new |
| `services_app/templates/services_app/base.html` | changed |
| `services_app/templates/services_app/booking_detail.html` | new |
| `services_app/templates/services_app/booking_form.html` | changed |
| `services_app/templates/services_app/booking_list.html` | new |
| `services_app/templates/services_app/provider_detail.html` | changed |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### The rules in one table

`services_app/services/booking.py`

```python
ALLOWED = {
    ("provider", Status.REQUESTED): [Status.ACCEPTED, Status.DECLINED],
    ("customer", Status.REQUESTED): [Status.CANCELLED],
    ("customer", Status.ACCEPTED): [Status.CANCELLED, Status.COMPLETED],
}
```

- The provider accepts or declines.
- The customer cancels or marks the work as completed.

### Which buttons to show

`services_app/services/booking.py`

```python
def next_steps(booking, user):
    """The statuses this user may choose now."""
    who = "customer" if user == booking.customer else "provider"
    steps = ALLOWED.get((who, booking.status), [])
    if booking.date > timezone.localdate():  # work in the future cannot be finished
        steps = [step for step in steps if step != Status.COMPLETED]
    return steps
```

- The page shows only these buttons.
- The view checks the same list again when a button is pressed.

### Only after completed work

`services_app/services/booking.py`

```python
def can_review(booking, user):
    done = booking.status == Status.COMPLETED
    return done and user == booking.customer and not hasattr(booking, "review")
```

- Only the customer can review.
- `hasattr` checks if a review already exists.

## Expected output

- A sample provider accepts at once and shows a fake phone number
- A real provider sees Accept and Decline buttons
- The review form appears only after the booking is completed

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The completed button is missing | Work in the future cannot be finished. Book for today to test it. |
| Two bookings at the same time | Check `is_busy` inside the form's `clean` method. |
| Anyone can write a review | Check `can_review` in the view, not only in the template. |

## Quick quiz

1. Who can accept a booking?

   <details><summary>Answer</summary>Only the owner of the provider.</details>

2. When can a customer write a review?

   <details><summary>Answer</summary>Once, after the booking is completed.</details>

3. Why do we check the rule again in the view?

   <details><summary>Answer</summary>A user can send any POST request, even without our button.</details>

---

Next: [Part 16](../part-16/README.md)
