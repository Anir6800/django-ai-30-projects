# Part 19: Testing and error pages

**Project:** Smart Parking Slot Finder | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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
- **setUp:** Runs before every test and creates fresh data for it.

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

1. Write logic tests first, because they are the easiest.
2. Test that a slot cannot be booked twice.
3. Test wrong input and private pages.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `parking/templates/404.html` | new |
| `parking/templates/500.html` | new |
| `parking/tests.py` | changed |

## Code explained

### Test the overlap rule

`parking/tests.py`

```python
def test_overlap(self):
    self.assertTrue(overlaps(10, 12, 11, 13))
    self.assertTrue(overlaps(10, 14, 11, 12))  # one period inside the other
    self.assertFalse(overlaps(10, 12, 12, 13))  # the slot is free again at 12
```

- Simple numbers are enough to test the rule.
- The last line checks the edge: 12 and 12.

### Test the booking

`parking/tests.py`

```python
def test_same_slot_cannot_be_booked_twice(self):
    booking = self.book()
    self.assertEqual((booking.slot.name, booking.price), ("C1", 40))
    self.assertIsNone(self.book(self.ravi, start=TEN + HOUR))
    self.assertIsNotNone(self.book(self.ravi, start=TEN + 2 * HOUR))  # right after it
```

- 2 hours at Rs 20 cost Rs 40.
- `None` means the area was full.

### Test the predictions

`parking/tests.py`

```python
def test_predictions(self):
    def record(day, hour, percent):  # 1 January 2024 was a Monday
        return SimpleNamespace(date=date(2024, 1, day), hour=hour, percent=percent)

    records = [record(1, 9, 80), record(8, 9, 60), record(2, 9, 40), record(6, 9, 10)]
    self.assertEqual(simple_average(records, 0, 9), 70)  # only the two Mondays
    self.assertEqual(nearest_neighbours(records, 0, 9, k=3), 60)  # no Saturday
```

- (80 + 60) / 2 = 70 for the two Mondays.
- (80 + 60 + 40) / 3 = 60 for the 3 nearest hours.

## Expected output

- The terminal shows `Ran 16 tests` and `OK`
- Every test uses a temporary database, so your data is safe
- With `DEBUG = False`, a wrong address shows your own 404 page

![Part 19 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Found 0 test(s)` | Test names must start with `test_`. |
| A test works today but fails tomorrow | Do not write fixed dates for bookings. Use tomorrow's date. |
| My 404 page is not showing | Django shows it only when `DEBUG = False`. |

## Quick quiz

1. Which command runs the tests?

   <details><summary>Answer</summary>python manage.py test</details>

2. Do tests change your real database?

   <details><summary>Answer</summary>No, Django creates a temporary one.</details>

3. Why do we test the edge 12:00 and 12:00?

   <details><summary>Answer</summary>Most mistakes with time happen at the edges.</details>

---

Next: [Part 20](../part-20/README.md)
