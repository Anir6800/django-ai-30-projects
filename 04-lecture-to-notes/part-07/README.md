# Part 07: List and detail pages

**Project:** Voice Lecture-to-Notes Converter | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read lectures from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/lectures/ in your browser.

## Build it yourself, step by step

1. Write `lecture_list` and `lecture_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `lecture_list.html` and `lecture_detail.html`.
4. Add a Lectures link to the menu.

## Files in this part

| File | Status |
|---|---|
| `lectures/templates/lectures/base.html` | changed |
| `lectures/templates/lectures/home.html` | changed |
| `lectures/templates/lectures/lecture_detail.html` | new |
| `lectures/templates/lectures/lecture_list.html` | new |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |

## Code explained

### Two database views

`lectures/views.py`

```python
def lecture_list(request):
    lectures = Lecture.objects.all()
    return render(request, "lectures/lecture_list.html", {"lectures": lectures})


def lecture_detail(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk)
    return render(request, "lectures/lecture_detail.html", {"lecture": lecture})
```

- `objects.all()` reads every lecture.
- `get_object_or_404` finds one lecture or shows a 404.

### A URL with a number

`lectures/urls.py`

```python
path("lectures/", views.lecture_list, name="lecture_list"),
path("lectures/<int:pk>/", views.lecture_detail, name="lecture_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each lecture

`lectures/templates/lectures/lecture_list.html`

```html
{% for lecture in lectures %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ lecture.title }}</h2>
      <p class="text-secondary mb-2">{{ lecture.subject }}</p>
      <p>{{ lecture.transcript|truncatewords:18 }}</p>
      <a href="{% url 'lecture_detail' lecture.pk %}">Read lecture</a>
    </div>
  </div>
```

- `truncatewords:18` shows only the start.
- `lecture.subject` prints the name of the linked subject.
- `{% url %}` builds the link with the lecture's number.

## Expected output

- `/lectures/` shows five lecture cards
- Read lecture opens the full text
- `/lectures/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'lecture_detail' lecture.pk %}`. |
| `lecture_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
