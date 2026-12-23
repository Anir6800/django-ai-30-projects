# Part 07: List and detail pages

**Project:** Fake Product Review Detector | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read reviews from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/reviews/ in your browser.

## Build it yourself, step by step

1. Write `review_list` and `review_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `review_list.html` and `review_detail.html`.
4. Add a Reviews link to the menu.

## Files in this part

| File | Status |
|---|---|
| `reviews/templates/reviews/base.html` | changed |
| `reviews/templates/reviews/home.html` | changed |
| `reviews/templates/reviews/review_detail.html` | new |
| `reviews/templates/reviews/review_list.html` | new |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |

## Code explained

### Two database views

`reviews/views.py`

```python
def review_list(request):
    context = {"reviews": Review.objects.all()}
    return render(request, "reviews/review_list.html", context)


def review_detail(request, pk):
    review = get_object_or_404(Review, pk=pk)
    return render(request, "reviews/review_detail.html", {"review": review})
```

- `objects.all()` reads every review.
- `get_object_or_404` finds one review or shows a 404.

### A URL with a number

`reviews/urls.py`

```python
path("reviews/", views.review_list, name="review_list"),
path("reviews/<int:pk>/", views.review_detail, name="review_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each review

`reviews/templates/reviews/review_list.html`

```html
{% for review in reviews %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ review.product }}</h2>
      <p class="text-secondary mb-2">Rating: {{ review.rating }} / 5</p>
      <p>{{ review.text|truncatewords:18 }}</p>
      <a href="{% url 'review_detail' review.pk %}">Read more</a>
    </div>
```

- The loop makes one card for every row.
- `{% url %}` builds the link with the row's number.

## Expected output

- `/reviews/` shows ten review cards
- Read more opens the full review
- `/reviews/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'review_detail' review.pk %}`. |
| `review_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
