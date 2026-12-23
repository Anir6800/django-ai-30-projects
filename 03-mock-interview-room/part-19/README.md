# Part 19: Testing and error pages

**Project:** AI Mock Interview Room | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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
| `interview/templates/404.html` | new |
| `interview/templates/500.html` | new |
| `interview/tests.py` | changed |

## Code explained

### Test the logic

`interview/tests.py`

```python
def test_marks_formula(self):
    result = score_answer(CLEAR, POINTS)  # 3 of 4 points, 36 words, no fillers
    self.assertEqual(result["missed"], ["finally"])
    self.assertEqual(result["score"], 82)  # 52.5 + 20 + 10
```

- 3 of 4 key points give 52.5 marks.
- 36 words give 20 and no fillers give 10.
- The total is 82.5. Python rounds a half to the nearest even number, so 82.

### Test the security

`interview/tests.py`

```python
def test_other_users_interview_is_hidden(self):
    interview = start_interview(self.ravi, self.role, [self.private])
    response = self.client.get(reverse("interview_detail", args=[interview.pk]))
    self.assertEqual(response.status_code, 404)
    url = reverse("interview_question", args=[interview.pk, 1])
    self.assertEqual(self.client.post(url, {"text": "hello"}).status_code, 404)
```

- Asha must not see Ravi's interview.
- Opening and sending an answer are both checked.

### Test the full flow

`interview/tests.py`

```python
def test_full_interview_saves_result(self):
    interview, response = self.finish()
    self.assertEqual(interview.score, 82)
    self.assertContains(response, "Demo mode")
    self.assertEqual(interview.answers.first().missed, ["finally"])
```

- `finish` answers all five questions like a browser.
- Then the test checks the page and the database.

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
