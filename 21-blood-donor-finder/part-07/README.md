# Part 07: List and detail pages

**Project:** Blood Donor Finder | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read donors from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/donors/ in your browser.

## Build it yourself, step by step

1. Write `donor_list` and `donor_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `donor_list.html` and `donor_detail.html`.
4. Write the emergency note in `_emergency.html`.
5. Add a Donors link to the menu.

## Files in this part

| File | Status |
|---|---|
| `donors/static/donors/style.css` | changed |
| `donors/templates/donors/_emergency.html` | new |
| `donors/templates/donors/base.html` | changed |
| `donors/templates/donors/donor_detail.html` | new |
| `donors/templates/donors/donor_list.html` | new |
| `donors/templates/donors/home.html` | changed |
| `donors/urls.py` | changed |
| `donors/views.py` | changed |

## Code explained

### Two database views

`donors/views.py`

```python
def donor_list(request):
    donors = Donor.objects.all()
    return render(request, "donors/donor_list.html", {"donors": donors})


def donor_detail(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    return render(request, "donors/donor_detail.html", {"donor": donor})
```

- `objects.all()` reads every donor.
- `get_object_or_404` finds one donor or shows a 404.

### A URL with a number

`donors/urls.py`

```python
path("donors/", views.donor_list, name="donor_list"),
path("donors/<int:pk>/", views.donor_detail, name="donor_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each donor

`donors/templates/donors/donor_list.html`

```html
{% for donor in donors %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <span class="blood float-end">{{ donor.blood_group }}</span>
      <h2 class="h5 mb-1">{{ donor.short_name }}</h2>
      <p class="text-secondary mb-2">{{ donor.area }}</p>
      <a href="{% url 'donor_detail' donor.pk %}">Read more</a>
    </div>
```

- We print `short_name`, not the full name.
- The phone number is never in this page.

## Expected output

- `/donors/` shows 24 donor cards with blood group
- Read more shows the area but not the phone number
- `/donors/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the row number: `{% url 'donor_detail' donor.pk %}`. |
| `donor_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
