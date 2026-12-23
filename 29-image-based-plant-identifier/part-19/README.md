# Part 19: Testing and error pages

**Project:** Image-Based Plant Identifier | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the points.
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
| `plantid/templates/404.html` | new |
| `plantid/templates/500.html` | new |
| `plantid/tests.py` | changed |

## Code explained

### Test the logic

`plantid/tests.py`

```python
def test_all_facts_equal_gives_100(self):
    best, second = find_matches(HIBISCUS, self.plants)
    self.assertEqual((best["plant"], best["score"]), (self.hibiscus, 100))
    self.assertEqual((second["score"], second["reasons"]), (60, "shape, edge"))
    self.assertEqual(get_confidence([best, second]), "good")
```

- Hibiscus and Mint are equal in shape and edge: 40 + 20 points.
- We know the right answer before the test runs.

### Test the security

`plantid/tests.py`

```python
def test_other_user_cannot_open_my_leaf(self):
    self.client.force_login(self.ravi)
    for name in ["leaf_detail", "leaf_update", "leaf_photo", "leaf_delete"]:
        response = self.client.get(reverse(name, args=[self.leaf.pk]))
        self.assertEqual(response.status_code, 404)
```

- Ravi must not see Asha's photo.
- Four pages are checked in one loop.

### Test without internet

`plantid/tests.py`

```python
def test_no_internet_uses_demo(self, post):
    with self.assertLogs("plantid.services.ai", "WARNING"):
        text, source = ai.get_opinion(self.leaf, self.matches)
    self.assertEqual(source, "demo")
    self.assertIn("Check the size.", text)
    self.assertNotIn("Check the shape.", text)
```

- `side_effect` makes the request fail on purpose.
- The app must use demo mode and not crash.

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
