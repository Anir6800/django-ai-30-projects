# Part 19: Testing and error pages

**Project:** Voice Lecture-to-Notes Converter | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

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
| `lectures/templates/404.html` | new |
| `lectures/templates/500.html` | new |
| `lectures/tests.py` | changed |

## Code explained

### Test the logic

`lectures/tests.py`

```python
def test_quiz_answer_is_hidden(self):
    questions = make_notes(TEXT)["questions"]
    self.assertGreaterEqual(len(questions), 3)
    for question in questions:
        self.assertIn(question["answer"], question["options"])
        self.assertEqual(len(set(question["options"])), 4)
        self.assertNotRegex(question["text"].lower(), rf"\b{question['answer']}\b")
```

- Every question must have four different choices.
- The answer must be a choice, but must not be visible in the question.

### Test the security

`lectures/tests.py`

```python
def test_audio_is_private(self):
    self.assertContains(self.upload(wav_file()), "No transcript yet")
    url = reverse("lecture_audio", args=[Lecture.objects.get(title="My audio").pk])
    response = self.client.get(url)
    self.assertEqual(b"".join(response.streaming_content)[:4], b"RIFF")
    response.close()
    self.client.force_login(self.ravi)
    self.assertEqual(self.client.get(url).status_code, 404)
```

- Asha uploads a real, very short WAV file.
- Ravi knows the address but still gets a 404.

### Test the full flow

`lectures/tests.py`

```python
def test_notes_and_quiz_are_saved(self):
    self.client.post(reverse("lecture_notes", args=[self.sample.pk]))
    notes = NoteSet.objects.get(owner=self.asha)
    answers = {f"q{i}": q["answer"] for i, q in enumerate(notes.questions)}
    answers["q0"] = "wrong word"
    self.client.post(reverse("notes_detail", args=[notes.pk]), answers)
    total = len(notes.questions)
    self.assertEqual(notes.results.get().score, round(100 * (total - 1) / total))
```

- The test makes notes and answers the quiz.
- One answer is wrong on purpose, so the score is not 100.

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
