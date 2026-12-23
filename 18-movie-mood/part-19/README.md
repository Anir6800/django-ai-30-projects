# Part 19: Testing and error pages

**Project:** Movie Mood Recommendation App | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Before the first show, the cinema staff play one minute of the film. Is the sound fine? Is the picture clear? Tests are that one minute, before the guests arrive.

- **Unit test:** Checks one small function, such as the film score.
- **Test client:** A pretend browser that opens pages inside a test.
- **Mock:** A fake replacement, so tests never call the real TMDB service.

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

1. Write picker tests first, because they are the easiest.
2. Add tests for sample films and a fake TMDB answer.
3. Test pages, rating rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `movies/templates/404.html` | new |
| `movies/templates/500.html` | new |
| `movies/tests.py` | changed |

## Code explained

### Test the logic

`movies/tests.py`

```python
def test_half_of_the_moods_gives_half_of_the_points(self):
    self.assertEqual(score_movie(Movie(**COMEDY), ["funny", "scary"])[0], 50)
```

- One of two moods must give 50%.
- No database is needed for this test.

### Test the security

`movies/tests.py`

```python
def test_other_users_film_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("movie_list")), "Home Video")
    for name in ["movie_detail", "movie_update", "movie_delete", "watch_save"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private film.
- The list and four pages are checked.

### Test the full flow

`movies/tests.py`

```python
def test_result_is_saved_and_private(self):
    response = self.client.post(reverse("pick"), {"moods": ["funny"]}, follow=True)
    self.assertContains(response, "Umbrella")
    self.assertContains(response, "Demo mode")
    self.assertNotContains(response, "Home Video")
    self.client.force_login(self.ravi)
    page = reverse("pick_detail", args=[Pick.objects.get().pk])
    self.assertEqual(self.client.get(page).status_code, 404)
```

- Find a funny film and check the saved page.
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

3. Why do we mock TMDB?

   <details><summary>Answer</summary>Tests must be fast, free and work without internet.</details>

---

Next: [Part 20](../part-20/README.md)
