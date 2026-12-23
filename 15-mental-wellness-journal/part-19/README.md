# Part 19: Testing and error pages

**Project:** Mental Wellness Journal | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for safety, privacy and the main features, and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the safety check.
- **Test client:** A pretend browser that opens pages inside a test.
- **Mock:** A fake replacement. Here it proves that the AI was not called.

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

1. Write tests for the safety check first. They are the most important.
2. Test that nothing is sent without permission.
3. Test pages, login rules, the PIN and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `journal/templates/404.html` | new |
| `journal/templates/500.html` | new |
| `journal/tests.py` | changed |

## Code explained

### Prove that nothing is sent

`journal/tests.py`

```python
def test_nothing_is_sent_without_consent(self, post):
    self.assertEqual(ai.get_reflection(self.entry, allow_ai=False)[1], "demo")
    post.assert_not_called()
```

- A test key is set, so the app could call the AI.
- `assert_not_called` proves that it did not.

### Help comes before AI

`journal/tests.py`

```python
def test_crisis_text_never_reaches_the_ai(self, post):
    with self.assertRaises(ai.HelpFirst):
        ai.get_reflection(Entry(mood=1, text=HEAVY), allow_ai=True)
    post.assert_not_called()
```

- Consent is given, but the text has crisis words.
- The AI must still not be called.

### Test the PIN

`journal/tests.py`

```python
def test_five_wrong_pins_log_out(self):
    self.add_pin()
    for _ in range(5):
        self.client.post(reverse("unlock"), {"pin": "0000"})
    self.assertIn("/accounts/login/", self.client.get(reverse("unlock")).url)
```

- The test types a wrong PIN five times.
- Then the user must log in again.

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
