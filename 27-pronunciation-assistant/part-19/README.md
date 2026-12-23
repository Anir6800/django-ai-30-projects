# Part 19: Testing and error pages

**Project:** AI Language Pronunciation Assistant | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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
| `speaking/templates/404.html` | new |
| `speaking/templates/500.html` | new |
| `speaking/tests.py` | changed |

## Code explained

### Test the logic

`speaking/tests.py`

```python
def test_close_and_extra_words(self):
    result = compare("next week", "next weak please")
    statuses = [item["status"] for item in result["words"]]
    self.assertEqual(statuses, ["correct", "close", "extra"])
    self.assertEqual(result["score"], 50)  # 1.5 points for 3 words
```

- One correct and one close word give 1.5 points.
- The list has 3 words, so the score is 1.5 / 3 = 50%.

### Test the security

`speaking/tests.py`

```python
def test_other_users_phrase_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("phrase_list")), "My secret phrase")
    for name in ["phrase_detail", "phrase_update", "phrase_delete", "phrase_practice"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private phrase.
- The list and four other pages are all checked.

### Test other languages

`speaking/tests.py`

```python
def test_hindi_words_stay_complete(self):
    self.assertEqual(split_words("मेरा नाम आशा है।"), ["मेरा", "नाम", "आशा", "है"])
```

- Vowel signs must stay with their letters.
- The Hindi full stop must be removed.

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
