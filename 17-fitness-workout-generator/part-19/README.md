# Part 19: Testing and error pages

**Project:** AI Fitness Workout Generator | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for safety, plans and privacy, and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as `fits`.
- **subTest:** Runs the same check with many values and names the one that fails.
- **Mock:** A fake replacement, so tests do not call the real AI.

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

1. Write tests for `fits` and the rest days.
2. Test 15 mixes of days and minutes in one test.
3. Test AI success, failure and private data.
4. Test pages, login rules and other users.
5. Add `404.html` and `500.html` in the templates folder.
6. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `fitness/templates/404.html` | new |
| `fitness/templates/500.html` | new |
| `fitness/tests.py` | changed |

## Code explained

### Test the hardest case

`fitness/tests.py`

```python
def test_every_limit_still_gives_a_plan(self):
    self.profile.limits = [key for key, label in Exercise.LIMITS]
    week = build_week(self.profile, list(Exercise.objects.all()))
    self.assertEqual(sum(bool(day["steps"]) for day in week), 3)
```

- All four sore areas are ticked.
- The user must still get three gentle workouts.

### Test privacy

`fitness/tests.py`

```python
def test_gemini_answer_and_private_limits(self, post):
    post.return_value.json.return_value = gemini("Well done for starting.")
    self.assertEqual(ai.get_tips(self.profile), ("Well done for starting.", "gemini"))
    self.assertNotIn("knee", post.call_args.kwargs["json"]["input"].lower())
```

- `patch` replaces the real network call.
- The sore knee must not be in the text for the AI.

### Test the login rule

`fitness/tests.py`

```python
def test_guest_must_log_in(self):
    self.client.logout()
    for name in ["exercise_create", "profile", "planner", "plan_list", "dashboard"]:
        self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)
```

- The test opens pages as a guest.
- Each page must lead to the login page.

## Expected output

- The terminal shows `Ran 16 tests` and `OK`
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
