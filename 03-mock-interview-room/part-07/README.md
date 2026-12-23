# Part 07: List and detail pages

**Project:** AI Mock Interview Room | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read questions from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

Open http://127.0.0.1:8000/questions/ in your browser.

## Build it yourself, step by step

1. Write `question_list` and `question_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `question_list.html` and `question_detail.html`.
4. Add a Questions link to the menu.

## Files in this part

| File | Status |
|---|---|
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/home.html` | changed |
| `interview/templates/interview/question_detail.html` | new |
| `interview/templates/interview/question_list.html` | new |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |

## Code explained

### Two database views

`interview/views.py`

```python
def question_list(request):
    questions = Question.objects.all()
    return render(request, "interview/question_list.html", {"questions": questions})


def question_detail(request, pk):
    question = get_object_or_404(Question, pk=pk)
    return render(request, "interview/question_detail.html", {"question": question})
```

- `objects.all()` reads every question.
- `get_object_or_404` finds one question or shows a 404.

### A URL with a number

`interview/urls.py`

```python
path("questions/", views.question_list, name="question_list"),
path("questions/<int:pk>/", views.question_detail, name="question_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each question

`interview/templates/interview/question_list.html`

```html
{% for question in questions %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h6 mb-2">{{ question.text }}</h2>
      <p class="text-secondary mb-2">
        {{ question.role }} | {{ question.get_level_display }}
      </p>
      <a href="{% url 'question_detail' question.pk %}">See key points</a>
    </div>
  </div>
```

- `get_level_display` shows Easy, not easy.
- `question.role` prints the name of the linked role.
- `{% url %}` builds the link with the question's number.

## Expected output

- `/questions/` shows 32 question cards
- See key points opens one question
- `/questions/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'question_detail' question.pk %}`. |
| `question_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
