# Part 07: List and detail pages

**Project:** AI Fitness Workout Generator | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read exercises from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/exercises/ in your browser.

## Build it yourself, step by step

1. Write `exercise_list` and `exercise_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `exercise_list.html` and `exercise_detail.html`.
4. Add a Exercises link to the menu.

## Files in this part

| File | Status |
|---|---|
| `fitness/templates/fitness/_badges.html` | new |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/exercise_detail.html` | new |
| `fitness/templates/fitness/exercise_list.html` | new |
| `fitness/templates/fitness/home.html` | changed |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### Two database views

`fitness/views.py`

```python
def exercise_list(request):
    exercises = Exercise.objects.all()
    return render(request, "fitness/exercise_list.html", {"exercises": exercises})


def exercise_detail(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    return render(request, "fitness/exercise_detail.html", {"exercise": exercise})
```

- `objects.all()` reads every exercise.
- `get_object_or_404` finds one exercise or shows a 404.

### A URL with a number

`fitness/urls.py`

```python
path("exercises/", views.exercise_list, name="exercise_list"),
path("exercises/<int:pk>/", views.exercise_detail, name="exercise_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each exercise

`fitness/templates/fitness/exercise_list.html`

```html
{% for exercise in exercises %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ exercise.name }}</h2>
      <p class="text-secondary mb-2">{{ exercise.get_muscle_display }}</p>
      {% include "fitness/_badges.html" %}
      <p>{{ exercise.how_to|truncatewords:12 }}</p>
      <a href="{% url 'exercise_detail' exercise.pk %}">Read more</a>
    </div>
```

- `{% include %}` puts in the small badges file.
- `truncatewords:12` shows only the start of the text.

## Expected output

- `/exercises/` shows 32 exercise cards from A to Z
- Read more opens the full exercise
- `/exercises/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'exercise_detail' exercise.pk %}`. |
| `exercise_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
