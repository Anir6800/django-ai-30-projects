# Part 19: Testing and error pages

**Project:** Smart Document Summarizer | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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
| `docs/templates/404.html` | new |
| `docs/templates/500.html` | new |
| `docs/tests.py` | changed |

## Code explained

### Test the reader

`docs/tests.py`

```python
def test_all_three_types_give_the_same_words(self):
    endings = ["pdf", "docx", "txt"]
    texts = [read_document(sample_file(ending)).split() for ending in endings]
    self.assertEqual(texts[0], texts[1])
    self.assertEqual(texts[1], texts[2])
```

- PDF, Word and text versions of one document are read.
- All three must give the same words.

### Test the promise

`docs/tests.py`

```python
def test_no_permission_means_nothing_is_sent(self, post):
    self.assertEqual(ai.get_summary(TEXT, "short", use_ai=False)[1], "demo")
    post.assert_not_called()
```

- We promised to send nothing without a tick.
- `assert_not_called` proves that no request was made.

### Test the security

`docs/tests.py`

```python
def test_uploaded_file_is_private(self):
    self.assertContains(self.upload(sample_file("pdf")), "Rainwater harvesting means")
    url = reverse("document_file", args=[Document.objects.get(title="My file").pk])
    response = self.client.get(url)
    self.assertEqual(b"".join(response.streaming_content)[:4], b"%PDF")
    response.close()
    self.client.force_login(self.ravi)
    self.assertEqual(self.client.get(url).status_code, 404)
```

- Asha uploads a PDF and can download it.
- Ravi knows the address but still gets a 404.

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
