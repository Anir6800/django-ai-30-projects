# Part 19: Testing and error pages

**Project:** Image Caption and Hashtag Maker | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the caption maker.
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
| `captions/templates/404.html` | new |
| `captions/templates/500.html` | new |
| `captions/tests.py` | changed |

## Code explained

### Test the logic

`captions/tests.py`

```python
def test_colour_light_and_shape(self):
    facts = read_photo(Image.new("RGB", (300, 200), (45, 110, 190)))
    self.assertEqual(facts, {"colours": ["blue"], "light": "soft", "shape": "wide"})
```

- We make a plain blue picture, so we know the right answer.
- 300 x 200 pixels is a wide photo.

### Test the security

`captions/tests.py`

```python
def test_other_users_post_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("post_list")), "Secret party")
    for name in ["post_detail", "post_photo", "post_update", "post_delete"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private post.
- The list, page, photo, edit and delete are all checked.

### Test the full flow

`captions/tests.py`

```python
def test_suggest_and_use_a_caption(self):
    page = self.client.post(reverse("post_suggest", args=[self.post.pk]), follow=True)
    self.assertContains(page, "Demo mode")
    suggestion = Suggestion.objects.get()
    self.client.post(reverse("suggestion_use", args=[suggestion.pk, 1]))
    self.post.refresh_from_db()
    self.assertEqual(self.post.caption, suggestion.captions[1])
    response = self.client.post(reverse("suggestion_use", args=[suggestion.pk, 7]))
    self.assertEqual(response.status_code, 404)
```

- The test presses the buttons like a browser.
- Caption number 7 does not exist, so the answer must be 404.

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
