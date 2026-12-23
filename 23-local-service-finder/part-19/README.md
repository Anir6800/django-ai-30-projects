# Part 19: Testing and error pages

**Project:** Local Service Finder | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function.
- **Test client:** A pretend browser that opens pages inside a test.
- **Mock:** A fake replacement, so tests never call the real Gemini API.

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
python manage.py test
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Write ranking tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test the booking steps and the hidden phone.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `services_app/templates/404.html` | new |
| `services_app/templates/500.html` | new |
| `services_app/tests.py` | changed |

## Code explained

### Test the logic

`services_app/tests.py`

```python
def test_one_review_is_not_enough(self):
    self.assertEqual(fair_rating([5]), 3.5)
    self.assertGreater(fair_rating([5, 5, 5, 4]), fair_rating([5]))
```

- (5 + 9) / 4 = 3.5, as we calculated by hand.
- More good reviews must give a higher number.

### Test the review rule

`services_app/tests.py`

```python
def test_review_only_after_completed_booking(self):
    self.book(self.sample)
    booking = Booking.objects.get()
    address = reverse("review_create", args=[booking.pk])
    self.client.post(address, {"stars": 5})
    self.assertEqual(Review.objects.count(), 0)
    self.set_status(booking, "completed")
    self.client.post(address, {"stars": 5})
    self.client.post(address, {"stars": 1})  # a second review is refused
    self.assertEqual(Review.objects.get().stars, 5)
```

- The first review is refused, because the work is not completed.
- The third try is refused, because one review is already saved.

### Test the booking rule

`services_app/tests.py`

```python
def test_same_time_cannot_be_booked_twice(self):
    self.book(self.sample)
    self.assertContains(self.book(self.sample), "already taken")
    self.assertEqual(Booking.objects.count(), 1)
```

- The same request is sent two times.
- Only one booking may be in the database.

## Expected output

- The terminal shows `Ran 18 tests` and `OK`
- Every test uses a temporary database, so your data is safe
- With `DEBUG = False`, a wrong address shows your own 404 page

![Part 19 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Found 0 test(s)` | Test names must start with `test_`. |
| Tests call the real AI | Use `patch` or set the key to empty in the test. |
| My 404 page is not showing | Django shows it only when `DEBUG = False`. |

## Quick quiz

1. Which command runs the tests?

   <details><summary>Answer</summary>python manage.py test</details>

2. Do tests change your real database?

   <details><summary>Answer</summary>No, Django creates a temporary one.</details>

3. Why do we mock the AI?

   <details><summary>Answer</summary>Tests must be fast, free and work without internet.</details>

---

Next: [Part 20](../part-20/README.md)
