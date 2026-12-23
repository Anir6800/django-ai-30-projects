# Part 15: Save results and show history

**Project:** AI Mock Interview Room | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every interview with its marks, so students can open old results and see their progress.

After this part you can:

- Save lists with JSONField
- Ask the AI only once per interview
- Continue an unfinished interview

## The idea in simple words

A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, so the view stays short.
- **State:** `finished_at` is empty while the interview is running and has a time when it is done.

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

Open http://127.0.0.1:8000/interviews/ in your browser.

## Build it yourself, step by step

1. Add the result fields to `Interview` and `Answer`, then migrate.
2. Write `finish_interview`.
3. Call it in `go_next` after the last question.
4. Lock the answers after the interview is finished.
5. Add list and delete pages.
6. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `interview/admin.py` | changed |
| `interview/migrations/0004_results.py` | new |
| `interview/models.py` | changed |
| `interview/services/session.py` | changed |
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/interview_detail.html` | changed |
| `interview/templates/interview/interview_list.html` | new |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |

## Code explained

### Mark and save

`interview/services/session.py`

```python
def finish_interview(interview):
    """Marks all answers, gets feedback once and saves everything."""
    answers = list(interview.answers.all())
    result = review(answers)
    for answer, marks in zip(answers, result["answers"]):
        for name in ["score", "found", "missed", "words", "fillers"]:
            setattr(answer, name, marks[name])
        answer.save()
    interview.score = result["score"]
    interview.feedback, interview.feedback_source = get_feedback(interview.role, result)
    interview.finished_at = timezone.now()
    interview.save()
```

- `zip` walks through answers and marks together. `setattr` fills each field.
- The feedback is requested once and saved.

### Finish after the last question

`interview/views.py`

```python
def go_next(interview):
    """Opens the next question. After the last one it saves the result and opens it."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
    if not interview.finished_at:
        finish_interview(interview)
    return redirect("interview_detail", pk=interview.pk)
```

- If a question is left, open it.
- If not, save the result only once.

### Fast history

`interview/views.py`

```python
def interview_list(request):
    interviews = request.user.interviews.select_related("role")
    return render(request, "interview/interview_list.html", {"interviews": interviews})
```

- Only the user's own interviews are read.
- `select_related` avoids one extra query per row.

## Expected output

- History lists every interview with its score
- An unfinished interview shows Continue
- Refreshing a result does not ask the AI again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such column: score` | Run `makemigrations` and `migrate`. |
| Interviews of all users are visible | Use `request.user.interviews`, not `Interview.objects.all()`. |
| Old interviews show 0% | They were made before today's change. Start a new one. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. How do we know that an interview is finished?

   <details><summary>Answer</summary>finished_at has a value.</details>

3. Why do we save the AI feedback?

   <details><summary>Answer</summary>To avoid asking again on every refresh.</details>

---

Next: [Part 16](../part-16/README.md)
