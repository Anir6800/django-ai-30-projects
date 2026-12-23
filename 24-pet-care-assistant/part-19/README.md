# Part 19: Testing and error pages

**Project:** Pet Care Assistant | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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

1. Write schedule tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test the Done button, the history and the emails.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `pets/templates/404.html` | new |
| `pets/templates/500.html` | new |
| `pets/tests.py` | changed |

## Code explained

### Test the short months

`pets/tests.py`

```python
def test_short_months(self):
    self.assertEqual(add_months(local(2025, 1, 31), 1), local(2025, 2, 28))
    self.assertEqual(add_months(local(2024, 1, 31), 1), local(2024, 2, 29))
    self.assertEqual(add_months(local(2025, 12, 15), 1), local(2026, 1, 15))
```

- 2025 has 28 days in February, 2024 has 29.
- The last line checks the step into a new year.

### Test the Done button

`pets/tests.py`

```python
def test_done_moves_the_date_and_saves_history(self):
    self.client.post(reverse("reminder_done", args=[self.reminder.pk]))
    self.reminder.refresh_from_db()
    self.assertEqual(self.reminder.due_at, self.late + timedelta(days=1))
    self.assertEqual(CareLog.objects.get().title, "Morning meal")
```

- The reminder was one hour late.
- Its new time is one day later, and the history has one line.

### Test the emails

`pets/tests.py`

```python
def test_one_mail_for_each_due_date(self):
    self.assertEqual(send_reminder_mails(timezone.now()), 1)
    self.assertIn("Morning meal for Tiger", mail.outbox[0].body)
    self.assertEqual(send_reminder_mails(timezone.now()), 0)  # not twice
```

- Django collects test emails in `mail.outbox`. Nothing is sent.
- The second run must send nothing.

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
