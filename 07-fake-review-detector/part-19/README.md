# Part 19: Testing and error pages

**Project:** Fake Product Review Detector | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the rules.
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

1. Write tests for the rules first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `reviews/templates/404.html` | new |
| `reviews/templates/500.html` | new |
| `reviews/tests.py` | changed |

## Code explained

### Test the logic

`reviews/tests.py`

```python
def test_loud_review_has_many_signs(self):
    found = names(LOUD, rating=5)
    for name in ["Many capital words", "Many ! marks", "Sales words"]:
        self.assertIn(name, found)
```

- The name says what must be true.
- The test looks for three signs in one loud review.

### Test the security

`reviews/tests.py`

```python
def test_other_users_review_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("review_list")), "Secret Lamp")
    for name in ["review_detail", "review_update", "review_delete"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private review.
- The list, detail, edit and delete pages are all checked.

### Test wrong files

`reviews/tests.py`

```python
def test_bad_files_are_refused(self):
    bad_rating = b"product,rating,text\nPen,9,Ink dries fast on thin paper\n"
    self.assertContains(self.upload(bad_rating), "the rating must be 1, 2, 3, 4 or 5")
    self.assertContains(self.upload(b"name,stars\nPen,4\n"), "must have the columns")
    photo = self.upload(b"\xff\xd8\xff", "photo.jpg")
    self.assertContains(photo, "Please choose a CSV file.")
    self.assertEqual(Review.objects.filter(owner=self.asha).count(), 0)
```

- A wrong rating, wrong columns and a photo are all refused.
- The last line checks that nothing was saved.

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
