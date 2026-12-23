# Part 07: List and detail pages

**Project:** AI Travel Day Planner | **Day 7 of 21** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read places from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/places/ in your browser.

## Build it yourself, step by step

1. Write `place_list` and `place_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `place_list.html` and `place_detail.html`.
4. Add a Places link to the menu.

## Files in this part

| File | Status |
|---|---|
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/home.html` | changed |
| `travel/templates/travel/place_detail.html` | new |
| `travel/templates/travel/place_list.html` | new |
| `travel/urls.py` | changed |
| `travel/views.py` | changed |

## Code explained

### Two database views

`travel/views.py`

```python
def place_list(request):
    places = Place.objects.all()
    return render(request, "travel/place_list.html", {"places": places})


def place_detail(request, pk):
    place = get_object_or_404(Place, pk=pk)
    return render(request, "travel/place_detail.html", {"place": place})
```

- `objects.all()` reads every place.
- `get_object_or_404` finds one place or shows a 404.

### A URL with a number

`travel/urls.py`

```python
path("places/", views.place_list, name="place_list"),
path("places/<int:pk>/", views.place_detail, name="place_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each place

`travel/templates/travel/place_list.html`

```html
{% for place in places %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ place.name }}</h2>
      <p class="text-secondary">{{ place.city }}: {{ place.get_interest_display }}</p>
      <p>{{ place.about|truncatewords:14 }}</p>
      <p class="small mb-2">
        {% if place.ticket %}Rs {{ place.ticket }}{% else %}Free{% endif %},
        {{ place.visit_minutes }} minutes
      </p>
      <a href="{% url 'place_detail' place.pk %}">Read more</a>
    </div>
```

- `get_interest_display` shows the readable name of a choice.
- `{% if %}` prints Free when the ticket is 0.

## Expected output

- `/places/` shows 24 place cards
- Read more opens the full page with timings
- `/places/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the row number: `{% url 'place_detail' place.pk %}`. |
| `place_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
