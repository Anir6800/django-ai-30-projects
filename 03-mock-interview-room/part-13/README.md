# Part 13: Main logic: score the answers

**Project:** AI Mock Interview Room | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Mark every answer with simple Python rules and show which key points were missed.

After this part you can:

- Search text for whole words
- Give marks with a clear formula
- Show found and missed points

## The idea in simple words

A teacher checks an exam with an answer key. Each expected point gets marks. A very short answer or too many `um` words loses a few marks. Our scorer works the same way.

- **Key point:** A word or idea that a good answer should have.
- **Weighted score:** Parts with different marks: 70 for points, 20 for length, 10 for clear speech.
- **Filler word:** A word such as um or basically that adds no meaning.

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
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/interviews/start/ in your browser.

## Build it yourself, step by step

1. Write `services/scorer.py`.
2. Use `review` in the `interview_detail` view.
3. Create `_result.html` with a progress bar and badges.
4. Start a Python Developer interview.
5. Copy answers from `samples/sample_answers.txt` to test.

## Files in this part

| File | Status |
|---|---|
| `interview/services/scorer.py` | new |
| `interview/templates/interview/_result.html` | new |
| `interview/templates/interview/interview_detail.html` | changed |
| `interview/views.py` | changed |

## Code explained

### The marks formula

`interview/services/scorer.py`

```python
point_marks = 70 * len(found) / len(points) if points else 0
length_marks = 20 * min(words, 30) / 30
clear_marks = max(0, 10 - 2 * fillers) if words >= 10 else 0
return {
    "score": round(point_marks + length_marks + clear_marks),
    "found": [point.split("/")[0] for point in found],
    "missed": [point.split("/")[0] for point in missed],
    "words": words,
    "fillers": fillers,
}
```

- Key points matter most: 70 marks.
- 30 words are enough for full length marks.
- Each filler word costs 2 of the last 10 marks.

### Find whole words only

`interview/services/scorer.py`

```python
def count_phrase(phrase, text):
    # The letter before and after must not be part of a longer word. A final "s" is fine.
    pattern = r"(?<!\w)" + re.escape(phrase.strip().lower()) + r"s?(?!\w)"
    return len(re.findall(pattern, text.lower()))
```

- `um` must not be found inside `number`.
- `s?` also accepts the plural, such as packages.

### Accept another name

`interview/services/scorer.py`

```python
def has_point(point, text):
    """A point such as "table/tables" is found if one of its names is in the text."""
    return any(count_phrase(name, text) for name in point.split("/") if name.strip())
```

- `primary key/pk` means either name is fine.
- `any` stops at the first name it finds.

## Expected output

- The result page shows one score for the interview
- Green badges are key points you said
- Red badges are key points you missed

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `um` is counted inside other words | Check the letters before and after the word in the pattern. |
| `division by zero` | Handle a question that has no key points. |
| A correct answer gets a low score | The scorer looks for words, not meaning. Add more names with a slash. |

## Quick quiz

1. An answer has 2 of 4 key points, 30 words and no fillers. What is the score?

   <details><summary>Answer</summary>35 + 20 + 10 = 65</details>

2. Why do we use a slash in key points?

   <details><summary>Answer</summary>To accept different names for the same idea.</details>

3. What can this scorer not do?

   <details><summary>Answer</summary>It cannot understand meaning. It only finds words.</details>

---

Next: [Part 14](../part-14/README.md)
