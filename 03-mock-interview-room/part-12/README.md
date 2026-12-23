# Part 12: Interview session with voice answers

**Project:** AI Mock Interview Room | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Ask five random questions, one by one, and accept each answer by voice or typing.

After this part you can:

- Build a flow with several pages
- Use the browser's speech recognition
- Always keep a typing option

## The idea in simple words

An interview is like a queue at a counter. One question comes forward, you answer it, and the next one is called. When the queue is empty, you get your result.

- **Speech recognition:** A browser feature that turns your voice into text.
- **Snapshot:** A copy of the question, saved with the answer, so old results never change.
- **Progressive enhancement:** The page works by typing. Voice is an extra for browsers that have it.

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

1. Create the `Interview` and `Answer` models and migrate.
2. Write `services/session.py`.
3. Create `StartForm` and `AnswerForm`.
4. Write the start, question and result views with URLs.
5. Create the templates and `voice.js`.
6. Test with typing first, then with Speak in Chrome or Edge.
7. Tell users: the browser may send their voice to its maker's servers.

## Files in this part

| File | Status |
|---|---|
| `interview/admin.py` | changed |
| `interview/forms.py` | changed |
| `interview/migrations/0003_interview_answer.py` | new |
| `interview/models.py` | changed |
| `interview/services/__init__.py` | new |
| `interview/services/session.py` | new |
| `interview/static/interview/voice.js` | new |
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/interview_detail.html` | new |
| `interview/templates/interview/interview_question.html` | new |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |
| `samples/sample_answers.txt` | new |

## Code explained

### Pick five questions

`interview/services/session.py`

```python
def start_interview(user, role, questions):
    questions = list(questions)
    count = min(QUESTIONS_PER_INTERVIEW, len(questions))
    chosen = random.sample(questions, count)  # random, without repeating
    interview = Interview.objects.create(owner=user, role=role)
    Answer.objects.bulk_create([
        Answer(interview=interview, number=number,
               question_text=question.text, key_points=question.key_points)
        for number, question in enumerate(chosen, start=1)
    ])
    return interview
```

- `random.sample` never picks the same question twice.
- `bulk_create` saves all five rows in one step.

### Put spoken words in the box

`interview/static/interview/voice.js`

```text
function addWords(event) {
  for (let i = event.resultIndex; i < event.results.length; i++) {
    if (!event.results[i].isFinal) continue;
    box.value = (box.value + " " + event.results[i][0].transcript).trim();
    document.getElementById("id_by_voice").value = "true";
  }
}
```

- The browser sends pieces of text.
- We use only final pieces, not guesses.
- The user can correct the text before saving.

### Move to the next question

`interview/views.py`

```python
def go_next(interview):
    """Opens the next question, or the result when no question is left."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
    return redirect("interview_detail", pk=interview.pk)
```

- The first unanswered question is opened.
- When none is left, the result page opens.

## Expected output

- Start opens Question 1 of 5
- Speak fills the box, or a message asks you to type
- After question 5 you see all your answers

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The microphone does nothing | Allow the microphone. It needs `127.0.0.1`, `localhost` or an HTTPS address. |
| `This browser has no speech recognition` | Type the answer, or try Chrome or Edge. |
| An old answer changed after editing a question | Copy the question text into `Answer`. Do not only link to it. |

## Quick quiz

1. Why must typing always work?

   <details><summary>Answer</summary>Not every browser supports speech recognition, and some users cannot speak.</details>

2. What does random.sample do?

   <details><summary>Answer</summary>It picks different items at random.</details>

3. Do we save the voice recording?

   <details><summary>Answer</summary>No. Our app saves only the text.</details>

---

Next: [Part 13](../part-13/README.md)
