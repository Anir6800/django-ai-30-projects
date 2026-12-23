# Part 19: Testing and error pages

**Project:** Blood Donor Finder | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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

1. Write tests for the blood group table first.
2. Add tests for demo mode and a fake Gemini answer.
3. Test that the phone number is hidden.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `donors/templates/404.html` | new |
| `donors/templates/500.html` | new |
| `donors/tests.py` | changed |

## Code explained

### Test the logic

`donors/tests.py`

```python
def test_rest_period(self):
    self.assertTrue(can_donate_by(Donor(last_donation=None), TODAY))
    self.assertTrue(can_donate_by(Donor(last_donation=days_ago(90)), TODAY))
    self.assertFalse(can_donate_by(Donor(last_donation=days_ago(89)), TODAY))
    woman = Donor(last_donation=days_ago(100), gap_days=120)
    self.assertFalse(can_donate_by(woman, TODAY))
```

- Day 90 is allowed and day 89 is not.
- Always test the exact limit.

### Test the privacy

`donors/tests.py`

```python
def test_phone_is_hidden_until_yes(self):
    self.assertNotContains(self.ask(self.donor), self.donor.phone)
    item = ContactRequest.objects.get()
    self.client.force_login(self.ravi)
    self.client.post(reverse("request_answer", args=[item.pk]), {"answer": "yes"})
    self.client.force_login(self.asha)
    page = self.client.get(reverse("need_detail", args=[self.need.pk]))
    self.assertContains(page, self.donor.phone)
```

- First the phone must be hidden.
- Ravi says yes. Only then can Asha see it.

### Test the full matching

`donors/tests.py`

```python
def test_matching(self):
    names = [match["donor"].short_name for match in matches_for(self.need)]
    self.assertEqual(names, ["Tara T.", "Ravi S."])  # same group first
```

- The test data has a far, a tired, a busy and a wrong donor.
- Only two donors are correct.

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
