# Part 07: List and detail pages

**Project:** Pet Care Assistant | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read pets from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/pets/ in your browser.

## Build it yourself, step by step

1. Write `pet_list` and `pet_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `pet_list.html` and `pet_detail.html`.
4. Add a Pets link to the menu.

## Files in this part

| File | Status |
|---|---|
| `pets/templates/pets/base.html` | changed |
| `pets/templates/pets/home.html` | changed |
| `pets/templates/pets/pet_detail.html` | new |
| `pets/templates/pets/pet_list.html` | new |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### Two database views

`pets/views.py`

```python
def pet_list(request):
    pets = Pet.objects.all()
    return render(request, "pets/pet_list.html", {"pets": pets})


def pet_detail(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    return render(request, "pets/pet_detail.html", {"pet": pet})
```

- `objects.all()` reads every pet.
- `get_object_or_404` finds one pet or shows a 404.

### A URL with a number

`pets/urls.py`

```python
path("pets/", views.pet_list, name="pet_list"),
path("pets/<int:pk>/", views.pet_detail, name="pet_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each pet

`pets/templates/pets/pet_list.html`

```html
{% for pet in pets %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ pet.name }}</h2>
      <p class="text-secondary mb-2">
        {{ pet.get_species_display }}{% if pet.breed %}, {{ pet.breed }}{% endif %}
      </p>
      <p class="mb-2">{{ pet.age }} old, {{ pet.weight }} kg</p>
      <a href="{% url 'pet_detail' pet.pk %}">Read more</a>
    </div>
  </div>
```

- `get_species_display` shows the readable name of a choice.
- `pet.age` calls the property from Part 5.

## Expected output

- `/pets/` shows 6 pet cards
- Read more shows the birthday, weight and notes
- `/pets/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the row number: `{% url 'pet_detail' pet.pk %}`. |
| `pet_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
