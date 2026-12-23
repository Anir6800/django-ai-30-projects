# Part 19: Testing and error pages

**Project:** Plant Disease Identifier | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the colour check.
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

1. Write the logic tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `plantcare/templates/404.html` | new |
| `plantcare/templates/500.html` | new |
| `plantcare/tests.py` | changed |

## Code explained

### Test the logic

`plantcare/tests.py`

```python
def test_brown_and_yellow_are_found(self):
    brown, yellow = check_leaf(make_leaf(BROWN, 30)), check_leaf(make_leaf(YELLOW, 30))
    self.assertEqual((brown["sign"], brown["shares"]["brown"]), ("brown", 30))
    self.assertEqual((yellow["sign"], yellow["shares"]["yellow"]), ("yellow", 30))
```

- We draw a green picture with a stripe of exactly 30%.
- So we know the right answer before the test runs.

### Test the security

`plantcare/tests.py`

```python
def test_other_user_cannot_open_my_leaf(self):
    self.client.force_login(self.ravi)
    for name in ["leaf_detail", "leaf_photo", "leaf_delete"]:
        response = self.client.get(reverse(name, args=[self.leaf.pk]))
        self.assertEqual(response.status_code, 404)
```

- Ravi must not see Asha's photo.
- The page, the photo and the delete page are all checked.

### Test the full flow

`plantcare/tests.py`

```python
def test_check_saves_a_possible_disease(self):
    response = self.client.post(reverse("leaf_check", args=[self.leaf.pk]), follow=True)
    self.assertContains(response, "Possible for Tomato, not certain")
    self.assertContains(response, "Demo mode")
    self.assertEqual(list(Checkup.objects.get().diseases.all()), [self.blight])
```

- The test presses the button like a browser.
- Then it checks the page and the database.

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
