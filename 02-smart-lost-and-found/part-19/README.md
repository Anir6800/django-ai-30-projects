# Part 19: Testing and error pages

**Project:** Smart Lost-and-Found Matcher | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the matcher.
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
| `lostfound/templates/404.html` | new |
| `lostfound/templates/500.html` | new |
| `lostfound/tests.py` | changed |

## Code explained

### Test the logic

`lostfound/tests.py`

```python
def test_same_item_gets_a_high_score(self):
    lost = make_item(self.library)
    found = make_item(self.library, kind="found")
    self.assertEqual(compare(lost, found)["score"], 100)
```

- The name says what must be true.
- Two equal reports must score 100.

### Test the security

`lostfound/tests.py`

```python
def test_other_user_cannot_change_my_item(self):
    self.client.force_login(self.ravi)
    for name in ["item_update", "item_delete", "item_matches"]:
        response = self.client.get(reverse(name, args=[self.lost.pk]))
        self.assertEqual(response.status_code, 404)
```

- Ravi must not edit or delete Asha's item.
- Three pages are checked in one loop.

### Test the upload

`lostfound/tests.py`

```python
def test_photo_is_saved_and_needs_login(self):
    self.client.post(reverse("item_create"), self.form_data(photo=make_photo()))
    photo = reverse("item_photo", args=[Item.objects.get(title="My bag").pk])
    self.assertEqual(self.client.get(photo)["Content-Type"], "image/jpeg")
    self.client.logout()
    self.assertEqual(self.client.get(photo).status_code, 302)
```

- The test sends a real small photo that Pillow made.
- After logout, the same address sends the guest to login.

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
