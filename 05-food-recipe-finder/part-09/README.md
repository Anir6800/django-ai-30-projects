# Part 09: Edit, delete and validation

**Project:** AI Food Recipe Finder | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every recipe has a real ingredient list.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

A family recipe book is never finished. You add a page, read it, correct the salt, and sometimes tear out a page. Before tearing, you ask once: are you sure?

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Recipe updated` shown on the next page.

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

1. Add `clean_minutes` and `clean_ingredients` to `RecipeForm`.
2. Write the `recipe_update` and `recipe_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `recipes/forms.py` | changed |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/confirm_delete.html` | new |
| `recipes/templates/recipes/recipe_detail.html` | changed |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### Your own rule

`recipes/forms.py`

```python
def clean_ingredients(self):
    text = self.cleaned_data["ingredients"]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 2:
        raise forms.ValidationError("Write at least 2 ingredients, one on each line.")
    return "\n".join(lines)
```

- The name must be `clean_` plus the field name.
- Empty lines are removed before we count.
- Always return the cleaned value.

### Edit an existing recipe

`recipes/views.py`

```python
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    form = RecipeForm(request.POST or None, instance=recipe)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Recipe updated.")
        return redirect("recipe_detail", pk=recipe.pk)
    return render(request, "recipes/form.html", {"form": form, "heading": "Edit recipe"})
```

- `instance=recipe` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`recipes/views.py`

```python
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == "POST":
        recipe.delete()
        messages.success(request, "Recipe deleted.")
        return redirect("recipe_list")
    return render(request, "recipes/confirm_delete.html", {"object": recipe})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A recipe with one ingredient shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second recipe | Pass `instance=recipe` to the form. |
| Field becomes empty after saving | Your `clean_` method must return the value. |
| Deleting works from a plain link | Only delete inside `if request.method == "POST"`. |

## Quick quiz

1. What does CRUD mean?

   <details><summary>Answer</summary>Create, Read, Update, Delete.</details>

2. What does instance= do in a form?

   <details><summary>Answer</summary>It connects the form to an existing row.</details>

3. Why delete only with POST?

   <details><summary>Answer</summary>So a simple link or a web crawler cannot delete data.</details>

---

Next: [Part 10](../part-10/README.md)
