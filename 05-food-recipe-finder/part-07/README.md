# Part 07: List and detail pages

**Project:** AI Food Recipe Finder | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read recipes from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is the menu card of a restaurant and a detail page is the full recipe in the kitchen. The number (pk) tells the cook which dish you want.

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
3. Add `ingredient_lines` and `step_lines` to the model.
4. Create `recipe_list.html` and `recipe_detail.html`.
5. Add a Recipes link to the menu.

## Files in this part

| File | Status |
|---|---|
| `recipes/models.py` | changed |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/home.html` | changed |
| `recipes/templates/recipes/recipe_detail.html` | new |
| `recipes/templates/recipes/recipe_list.html` | new |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### Two database views

`recipes/views.py`

```python
def recipe_list(request):
    recipes = Recipe.objects.all()
    return render(request, "recipes/recipe_list.html", {"recipes": recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    return render(request, "recipes/recipe_detail.html", {"recipe": recipe})
```

- `objects.all()` reads every recipe.
- `get_object_or_404` finds one recipe or shows a 404.

### A URL with a number

`recipes/urls.py`

```python
path("recipes/", views.recipe_list, name="recipe_list"),
path("recipes/<int:pk>/", views.recipe_detail, name="recipe_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Text lines become a list

`recipes/models.py`

```python
def ingredient_lines(self):
    return [line.strip() for line in self.ingredients.splitlines() if line.strip()]

def step_lines(self):
    return [line.strip() for line in self.steps.splitlines() if line.strip()]
```

- `splitlines()` cuts the text at every new line.
- The template loops over this list to make bullet points.

## Expected output

- `/recipes/` shows 14 recipe cards
- Read more opens the ingredients and numbered steps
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
