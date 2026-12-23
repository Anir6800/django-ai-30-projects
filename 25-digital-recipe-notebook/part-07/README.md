# Part 07: List and detail pages

**Project:** Digital Recipe Notebook | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read recipes from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

The list page is the index at the front of a recipe notebook. The detail page is the full recipe. The number (pk) works like a page number.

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

Open http://127.0.0.1:8000/recipes/ in your browser.

## Build it yourself, step by step

1. Write `recipe_list` and `recipe_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Add `step_lines` to the Recipe model.
4. Create `recipe_list.html` and `recipe_detail.html`.
5. Add a Recipes link to the menu.

## Files in this part

| File | Status |
|---|---|
| `notebook/models.py` | changed |
| `notebook/templates/notebook/base.html` | changed |
| `notebook/templates/notebook/home.html` | changed |
| `notebook/templates/notebook/recipe_detail.html` | new |
| `notebook/templates/notebook/recipe_list.html` | new |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### Two database views

`notebook/views.py`

```python
def recipe_list(request):
    recipes = Recipe.objects.all()
    return render(request, "notebook/recipe_list.html", {"recipes": recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    return render(request, "notebook/recipe_detail.html", {"recipe": recipe})
```

- `objects.all()` reads every recipe.
- `get_object_or_404` finds one recipe or shows a 404.

### A URL with a number

`notebook/urls.py`

```python
path("recipes/", views.recipe_list, name="recipe_list"),
path("recipes/<int:pk>/", views.recipe_detail, name="recipe_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show the linked rows

`notebook/templates/notebook/recipe_detail.html`

```html
<h2 class="h5">Ingredients</h2>
<ul>
  {% for item in recipe.ingredients.all %}
  <li>{{ item }}</li>
  {% empty %}
  <li>No ingredients yet</li>
  {% endfor %}
</ul>
```

- `recipe.ingredients.all` reads the ingredients of this recipe only.
- `<ul>` makes bullets and `<ol>` makes numbers.

## Expected output

- `/recipes/` shows ten recipe cards
- Read more opens ingredients with amounts and numbered steps
- `/recipes/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'recipe_detail' recipe.pk %}`. |
| `recipe_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
