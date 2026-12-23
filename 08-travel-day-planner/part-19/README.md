# Part 19: Testing and error pages

**Project:** AI Travel Day Planner | **Day 19 of 21** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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

1. Write planner tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `travel/templates/404.html` | new |
| `travel/templates/500.html` | new |
| `travel/tests.py` | changed |

## Code explained

### Test the logic

`travel/tests.py`

```python
def test_nearest_place_is_first(self):
    plan = self.plan([make_place("Far", lat=23.10), make_place("Near")])
    self.assertEqual([stop["name"] for stop in plan["stops"]], ["Near", "Far"])
```

- The far place is written first on purpose.
- The planner must still choose the near one.

### Test the security

`travel/tests.py`

```python
def test_other_users_data_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("place_list")), "Secret Garden")
    address = reverse("place_detail", args=[self.private.pk])
    self.assertEqual(self.client.get(address).status_code, 404)
    self.client.force_login(self.ravi)
    address = reverse("trip_detail", args=[self.trip.pk])
    self.assertEqual(self.client.get(address).status_code, 404)
```

- Asha must not see Ravi's private place.
- Ravi must not open Asha's trip.

### Test the full flow

`travel/tests.py`

```python
def test_plan_is_saved(self):
    response = self.client.post(reverse("trip_detail", args=[self.trip.pk]), follow=True)
    self.assertContains(response, "Old Fort")
    self.assertContains(response, "Demo answer")
    self.assertEqual(len(Plan.objects.get().stops), 1)
```

- The test presses the button like a browser.
- Then it checks the page and the database.

## Expected output

- The terminal shows `Ran 17 tests` and `OK`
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
