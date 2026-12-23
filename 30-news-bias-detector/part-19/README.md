# Part 19: Testing and error pages

**Project:** AI News Summary and Bias Detector | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, without opening any page.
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

1. Write tests for the main logic first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `news/templates/404.html` | new |
| `news/templates/500.html` | new |
| `news/tests.py` | changed |

## Code explained

### Test the logic

`news/tests.py`

```python
def test_only_whole_words_and_longest_phrase(self):
    self.assertEqual(signs.find_signs("The hateful ruins were neverending."), [])
    self.assertEqual(signs.find_signs("Everyone knows it.")[0]["kind"], "unnamed")
```

- `hateful` and `ruins` must not be marked.
- The longer phrase must win over `everyone`.

### Test the safety

`news/tests.py`

```python
def test_html_in_a_story_is_shown_as_text(self):
    self.sample.text = "<script>alert(1)</script> " + LOUD
    self.sample.save()
    url = reverse("article_check", args=[self.sample.pk])
    response = self.client.post(url, follow=True)
    self.assertNotContains(response, "<script>alert(1)")
    self.assertContains(response, "&lt;script&gt;alert(1)")
```

- A story with a script tag is checked.
- The page must show it as text and never run it.

### Test the full flow

`news/tests.py`

```python
def test_import_and_search(self):
    feed = (settings.BASE_DIR / "samples/sample_feed.xml").read_text()
    data = {"category": self.category.pk, "feed": feed}
    for _ in range(2):  # the second import adds nothing
        self.client.post(reverse("article_import"), data)
    self.assertEqual(self.asha.articles.count(), 3)
```

- The same feed is imported two times.
- Only 3 stories are saved, because repeated ones are skipped.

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
