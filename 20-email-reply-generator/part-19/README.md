# Part 19: Testing and error pages

**Project:** AI Email Reply Generator | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the intent check.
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

1. Write tests for the intent check first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/templates/404.html` | new |
| `mailhelper/templates/500.html` | new |
| `mailhelper/tests.py` | changed |

## Code explained

### Test the logic

`mailhelper/tests.py`

```python
def test_kinds_of_email(self):
    examples = [
        ("Broken tap", "Nobody came to repair it.", "complaint"),
        ("Project meeting", "Are you free on Thursday?", "meeting"),
        ("Python exam", "Which chapters are important? Thank you.", "question"),
        ("Sunday", "The sky is blue.", "other"),
    ]
    for subject, body, intent in examples:
        with self.subTest(subject=subject):
            self.assertEqual(detect_intent(subject, body)["intent"], intent)
```

- One small email for each kind.
- The question also says thank you, but it must still be a question.

### Test safe filling

`mailhelper/tests.py`

```python
def test_user_text_is_never_filled_again(self):
    values = {"name": "{points}", "points": "secret"}
    self.assertEqual(fill("Hi {name} {other} {0.x}", values), "Hi {points} {other} {0.x}")
```

- A user can write `{points}` as a name.
- Our code must not fill it a second time.

### Test the security

`mailhelper/tests.py`

```python
def test_private_rows_are_hidden(self):
    self.assertNotContains(self.client.get(reverse("email_template_list")), "Ravi")
    pages = [("email_template_detail", self.private),
             ("email_template_update", self.private),
             ("received_email_detail", self.other),
             ("received_email_delete", self.other)]
    for name, row in pages:
        response = self.client.get(reverse(name, args=[row.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's template or Ravi's email.
- Detail, edit and delete pages are checked.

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
