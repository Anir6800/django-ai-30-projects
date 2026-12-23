# Part 15: Save notes and quiz results

**Project:** Voice Lecture-to-Notes Converter | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every set of notes, let students answer the quiz, and keep each quiz score.

After this part you can:

- Save lists with JSONField
- Check answers on the server
- Show old notes and results

## The idea in simple words

A teacher keeps both your notebook and your test marks. Next month you can open the notebook again and see if your marks have improved.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **require_POST:** A decorator that refuses to run a view from a plain link.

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

Open http://127.0.0.1:8000/notes/ in your browser.

## Build it yourself, step by step

1. Create the `NoteSet` and `QuizResult` models and migrate.
2. Write `services/study.py`.
3. Change Make notes to a POST button.
4. Add list, detail and delete pages. Remove `lecture_notes.html`.
5. Create `_quiz.html` with radio buttons.
6. Add My notes to the menu.

## Files in this part

| File | Status |
|---|---|
| `lectures/admin.py` | changed |
| `lectures/migrations/0005_notes_quiz.py` | new |
| `lectures/models.py` | changed |
| `lectures/services/study.py` | new |
| `lectures/templates/lectures/_quiz.html` | new |
| `lectures/templates/lectures/base.html` | changed |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/templates/lectures/notes_detail.html` | new |
| `lectures/templates/lectures/notes_list.html` | new |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |

## Code explained

### Make and save

`lectures/services/study.py`

```python
def create_notes(user, lecture):
    notes, source = get_notes(lecture.transcript)
    return NoteSet.objects.create(owner=user, lecture=lecture, source=source, **notes)
```

- Notes come from Gemini or from our own code.
- `**notes` fills summary, sections and questions.

### Mark the quiz

`lectures/services/study.py`

```python
def check_quiz(notes, answers):
    """answers has one text for every question, in the same order."""
    pairs = list(zip(notes.questions, answers))
    correct = sum(question["answer"] == answer for question, answer in pairs)
    score = round(100 * correct / len(pairs)) if pairs else 0
    return QuizResult.objects.create(notes=notes, answers=answers, score=score)
```

- `zip` puts each question beside its answer.
- `sum` counts the `True` values.

### Receive the answers

`lectures/views.py`

```python
def notes_detail(request, pk):
    notes = get_object_or_404(NoteSet, pk=pk, owner=request.user)
    if request.method == "POST":
        count = len(notes.questions)
        answers = [request.POST.get(f"q{i}", "")[:200] for i in range(count)]
        result = check_quiz(notes, answers)
        messages.success(request, f"Quiz saved. Your score is {result.score}%.")
        return redirect("notes_detail", pk=notes.pk)
    result = None if "again" in request.GET else notes.results.first()
```

- Only the owner can open or answer.
- `q0`, `q1` and so on are the names of the radio buttons.
- The server checks the answers, not JavaScript.

## Expected output

- Make notes opens a saved page
- The quiz shows Correct or Wrong for every answer
- My notes lists the last quiz score

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: lectures_noteset` | Run `makemigrations` and `migrate`. |
| `405 Method Not Allowed` | Make notes must be a POST form, not a link. |
| You can choose two answers | All radio buttons of one question need the same `name`. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we check the quiz on the server?

   <details><summary>Answer</summary>A user can change JavaScript and HTML in the browser.</details>

3. Why is Make notes a POST button?

   <details><summary>Answer</summary>It creates a new row in the database.</details>

---

Next: [Part 16](../part-16/README.md)
