# Part 07: List and detail pages

**Project:** Mental Wellness Journal | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read entries from the database and show them on a journal page and a page for one entry.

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

Open http://127.0.0.1:8000/entries/ in your browser.

## Build it yourself, step by step

1. Write `entry_list` and `entry_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `entry_list.html` and `entry_detail.html`.
4. Add a Journal link to the menu.

## Files in this part

| File | Status |
|---|---|
| `journal/static/journal/style.css` | changed |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/entry_detail.html` | new |
| `journal/templates/journal/entry_list.html` | new |
| `journal/templates/journal/home.html` | changed |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### Two database views

`journal/views.py`

```python
def entry_list(request):
    entries = Entry.objects.all()
    return render(request, "journal/entry_list.html", {"entries": entries})


def entry_detail(request, pk):
    entry = get_object_or_404(Entry, pk=pk)
    return render(request, "journal/entry_detail.html", {"entry": entry})
```

- `objects.all()` reads every entry, newest date first.
- `get_object_or_404` finds one entry or shows a 404.

### A URL with a number

`journal/urls.py`

```python
path("entries/", views.entry_list, name="entry_list"),
path("entries/<int:pk>/", views.entry_detail, name="entry_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each entry

`journal/templates/journal/entry_list.html`

```html
{% for entry in entries %}
<div class="card mb-3">
  <div class="card-body">
    <span class="badge mood mood-{{ entry.mood }}">{{ entry.get_mood_display }}</span>
    <h2 class="h6 mb-1">{{ entry.date|date:"l, d M Y" }}</h2>
    <p class="small text-secondary mb-2">{{ entry.feeling_names|join:", " }}</p>
    <p class="mb-2">{{ entry.text|truncatewords:18 }}</p>
    <a href="{% url 'entry_detail' entry.pk %}">Open</a>
  </div>
```

- `get_mood_display` shows the name, not the number.
- `truncatewords:18` shows only the start.

## Expected output

- `/entries/` shows eight sample entries
- Open shows the full text of one entry
- `/entries/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'entry_detail' entry.pk %}`. |
| `entry_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
