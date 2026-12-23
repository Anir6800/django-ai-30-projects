# Part 07: List and detail pages

**Project:** Image-Based Plant Identifier | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read plants from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/plants/ in your browser.

## Build it yourself, step by step

1. Write `plant_list` and `plant_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create the list and detail templates.
4. Add the note from `_safety_note.html`.
5. Add a Plants link to the menu.

## Files in this part

| File | Status |
|---|---|
| `plantid/templates/plantid/_safety_note.html` | new |
| `plantid/templates/plantid/base.html` | changed |
| `plantid/templates/plantid/home.html` | changed |
| `plantid/templates/plantid/plant_detail.html` | new |
| `plantid/templates/plantid/plant_list.html` | new |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |

## Code explained

### Two database views

`plantid/views.py`

```python
def plant_list(request):
    plants = Plant.objects.select_related("plant_type")
    return render(request, "plantid/plant_list.html", {"plants": plants})


def plant_detail(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    return render(request, "plantid/plant_detail.html", {"plant": plant})
```

- `select_related` reads each plant and its type in one query.
- `get_object_or_404` finds one plant or shows a 404.

### Show the text, not the code

`plantid/templates/plantid/plant_detail.html`

```html
<ul>
  <li>Shape: {{ plant.get_leaf_shape_display }}</li>
  <li>Edge: {{ plant.get_leaf_edge_display }}</li>
  <li>Size: {{ plant.get_leaf_size_display }}</li>
  <li>Smell: {{ plant.get_leaf_smell_display }}</li>
  <li>Colour: {{ plant.get_leaf_colour_display }}</li>
</ul>
```

- The database has `heart`. `get_leaf_shape_display` shows Heart.
- Django makes this method for every field with choices.

### A safety note

`plantid/templates/plantid/_safety_note.html`

```html
<p class="alert alert-warning small mb-0 mt-3">
  Never eat a plant, or use it as medicine, because of this app. The result can be wrong,
  and some common plants are harmful. Ask a person who knows plants well.
</p>
```

- The note is one small file, so all pages show the same text.
- Eating the wrong plant can be dangerous.

## Expected output

- `/plants/` shows 15 plant cards
- Each card has the plant type and leaf shape
- `/plants/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'plant_detail' plant.pk %}`. |
| `TemplateDoesNotExist` | Check the folder `templates/plantid/` and the file name. |

## Quick quiz

1. What does select_related do?

   <details><summary>Answer</summary>It reads the linked plant type in the same query, so the page is faster.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. Why do we show a safety note?

   <details><summary>Answer</summary>The app can be wrong, and some plants are harmful.</details>

---

Next: [Part 08](../part-08/README.md)
