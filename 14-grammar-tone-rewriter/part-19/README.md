# Part 19: Testing and error pages

**Project:** AI Grammar and Tone Rewriter | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the grammar rules.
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

1. Write tests for the grammar rules first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `writer/templates/404.html` | new |
| `writer/templates/500.html` | new |
| `writer/tests.py` | changed |

## Code explained

### Test the logic

`writer/tests.py`

```python
def test_common_mistakes_are_fixed(self):
    text, changes = fix_grammar(WRONG)
    self.assertEqual(text, RIGHT)
    self.assertIn({"name": "Double word", "before": "the the", "after": "the"}, changes)
```

- One wrong sentence checks six rules at once.
- The second line checks that the change was written down.

### Test that good text is safe

`writer/tests.py`

```python
def test_correct_text_stays_the_same(self):
    others = ["She said that that book is new, i.e. unread.", "It costs 2,500 rupees."]
    for text in [RIGHT, *others]:
        self.assertEqual(fix_grammar(text), (text, []))
```

- A rule that changes correct English is worse than no rule.
- The second value is an empty list, so there are no changes.

### Test the security

`writer/tests.py`

```python
def test_other_users_draft_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("draft_list")), "Secret letter")
    for name in ["draft_detail", "draft_update", "draft_delete"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private draft.
- The list, detail, edit and delete pages are all checked.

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
