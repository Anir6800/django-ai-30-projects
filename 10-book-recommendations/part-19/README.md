# Part 19: Testing and error pages

**Project:** AI Book Recommendation Platform | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Before a book is printed, someone reads it to find mistakes. One mistake found early is cheap. The same mistake in a thousand copies is not. Tests read our code before the users do.

- **Unit test:** Checks one small function, such as the recommender.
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

1. Write recommender tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, rating rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `books/templates/404.html` | new |
| `books/templates/500.html` | new |
| `books/tests.py` | changed |

## Code explained

### Test the logic

`books/tests.py`

```python
def test_stars_become_points(self):
    bad = Reading(book=self.poems, rating=1)
    genres, moods = learn_taste([Reading(book=self.liked, rating=5), bad])
    self.assertEqual((genres["mystery"], genres["ideas"], moods["calm"]), (2, -2, -2))
```

- 5 stars must give +2 and 1 star must give -2.
- No database is needed for this test.

### Test the security

`books/tests.py`

```python
def test_other_users_book_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("book_list")), "Secret Diary")
    for name in ["book_detail", "book_update", "book_delete", "reading_save"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private book.
- The list and four pages are checked.

### Test the full flow

`books/tests.py`

```python
def test_suggestion_is_saved_and_private(self):
    Reading.objects.create(owner=self.asha, book=self.first, status="finished", rating=5)
    response = self.client.post(reverse("suggest"), {"genre": ""}, follow=True)
    self.assertContains(response, "Case Two")
    self.assertNotContains(response, "Secret Diary")
    self.client.force_login(self.ravi)
    page = reverse("suggestion_detail", args=[Suggestion.objects.get().pk])
    self.assertEqual(self.client.get(page).status_code, 404)
```

- A 5-star mystery must bring another mystery.
- Then another user tries to open the result.

## Expected output

- The terminal shows `Ran 17 tests` and `OK`
- Every test uses a temporary database, so your data is safe
- With `DEBUG = False`, a wrong address shows your own 404 page

![Part 19 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Found 0 test(s)` | Test names must start with `test_`. |
| Tests call the real service | Use `patch`, or keep the key empty in the test. |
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
