# Part 07: List and detail pages

**Project:** Plant Disease Identifier | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read diseases from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/diseases/ in your browser.

## Build it yourself, step by step

1. Write `disease_list` and `disease_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `_sign.html` for the coloured badge.
4. Create the list and detail templates.
5. Add the note from `_expert_note.html`.
6. Add a Diseases link to the menu.

## Files in this part

| File | Status |
|---|---|
| `plantcare/static/plantcare/style.css` | changed |
| `plantcare/templates/plantcare/_expert_note.html` | new |
| `plantcare/templates/plantcare/_sign.html` | new |
| `plantcare/templates/plantcare/base.html` | changed |
| `plantcare/templates/plantcare/disease_detail.html` | new |
| `plantcare/templates/plantcare/disease_list.html` | new |
| `plantcare/templates/plantcare/home.html` | changed |
| `plantcare/urls.py` | changed |
| `plantcare/views.py` | changed |

## Code explained

### Two database views

`plantcare/views.py`

```python
def disease_list(request):
    diseases = Disease.objects.select_related("crop")
    return render(request, "plantcare/disease_list.html", {"diseases": diseases})


def disease_detail(request, pk):
    disease = get_object_or_404(Disease, pk=pk)
    return render(request, "plantcare/disease_detail.html", {"disease": disease})
```

- `select_related` reads each disease and its crop in one query.
- `get_object_or_404` finds one disease or shows a 404.

### A URL with a number

`plantcare/urls.py`

```python
path("diseases/", views.disease_list, name="disease_list"),
path("diseases/<int:pk>/", views.disease_detail, name="disease_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### An honest note on every result

`plantcare/templates/plantcare/_expert_note.html`

```html
<p class="alert alert-warning small mb-0 mt-3">
  This is general information, not an expert's advice. Before you use any chemical,
  ask your local agriculture office
  or call the Kisan Call Centre: 1800-180-1551 (free in India).
</p>
```

- The note is one small file, so all pages show the same text.
- A wrong treatment can harm a crop, so we send people to an expert.

## Expected output

- `/diseases/` shows 15 disease cards
- Each card has a badge with the main sign
- `/diseases/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'disease_detail' disease.pk %}`. |
| The badge has no text | Pass the label: `with sign=... label=...` in the include tag. |

## Quick quiz

1. What does select_related do?

   <details><summary>Answer</summary>It reads the linked crop in the same query, so the page is faster.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. Why do we show a note about experts?

   <details><summary>Answer</summary>The app gives general information and can be wrong.</details>

---

Next: [Part 08](../part-08/README.md)
