# Part 11: Private data for each user

**Project:** Digital Recipe Notebook | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every recipe to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Two sisters share one kitchen shelf, but each has her own notebook with her name on it. Both can read the printed cookbook. Nobody writes in the other's notebook.

- **ForeignKey:** A link from one table to another. One user can have many recipes.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Custom QuerySet:** Your own reusable filter, such as `visible_to(user)`.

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

1. Add the `owner` field to `Recipe`.
2. Add `RecipeQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `recipe_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My recipe or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `notebook/admin.py` | changed |
| `notebook/management/commands/seed_demo.py` | changed |
| `notebook/migrations/0002_recipe_owner.py` | new |
| `notebook/models.py` | changed |
| `notebook/templates/notebook/recipe_detail.html` | changed |
| `notebook/templates/notebook/recipe_list.html` | changed |
| `notebook/views.py` | changed |

## Code explained

### One rule, used everywhere

`notebook/models.py`

```python
class RecipeQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample recipes (no owner) plus the user's own recipes."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample recipes.
- Every page uses this same rule.

### Save the owner

`notebook/views.py`

```python
def recipe_create(request):
    form = RecipeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recipe = form.save(commit=False)
        recipe.owner = request.user
        recipe.save()
        messages.success(request, "Recipe added.")
        return redirect("recipe_detail", pk=recipe.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`notebook/views.py`

```python
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    form = RecipeForm(request.POST or None, instance=recipe)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the recipe exists.

## Expected output

- Sample recipes have a grey badge
- Your own recipe has a green badge and Edit/Delete buttons
- Another user cannot open your recipe

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample recipes have no owner. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| `no such column: owner_id` | Run `makemigrations` and `migrate`. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Is hiding the Edit button enough?

   <details><summary>Answer</summary>No. The view must also check the owner.</details>

---

Next: [Part 12](../part-12/README.md)
