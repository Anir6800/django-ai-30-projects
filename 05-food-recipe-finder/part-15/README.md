# Part 15: Save results and show history

**Project:** AI Food Recipe Finder | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every search, so users can open old results and ideas again.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Build a history page

## The idea in simple words

Mother writes the week's menu on a calendar. Next month she can look back and say: that dish was good, let us make it again.

- **Snapshot:** We save the result as it was that day, even if a recipe changes later.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Redirect after POST:** The result has its own address, so a refresh does not search again.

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

Open http://127.0.0.1:8000/find/ in your browser.

## Build it yourself, step by step

1. Create the `FoodSearch` model and migrate.
2. Write `services/search.py`.
3. Make the `find` view save and redirect.
4. Add list, detail and delete pages.
5. Add Find and History to the menu for logged-in users.

## Files in this part

| File | Status |
|---|---|
| `recipes/admin.py` | changed |
| `recipes/migrations/0004_food_search.py` | new |
| `recipes/models.py` | changed |
| `recipes/services/search.py` | new |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/find.html` | changed |
| `recipes/templates/recipes/search_detail.html` | new |
| `recipes/templates/recipes/search_list.html` | new |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### One function for the full job

`recipes/services/search.py`

```python
def run_search(user, ingredients, max_minutes=None):
    profile, created = FoodProfile.objects.get_or_create(owner=user)
    foods = list(Ingredient.objects.all())
    recipes = Recipe.objects.visible_to(user)
    result = find_recipes(ingredients, profile, recipes, foods, max_minutes)
    idea, source = get_idea(split_names(ingredients), profile, build_index(foods))
    best = result["results"][0]["score"] if result["results"] else 0
    return FoodSearch.objects.create(
        owner=user, ingredients=ingredients, max_minutes=max_minutes,
        diet=profile.diet, allergies=profile.allergies, best_score=best,
        idea=idea, idea_source=source, **result,
    )
```

- Read the profile, find recipes, get an idea, save.
- `**result` fills results, hidden and not_known.

### A very short view

`recipes/views.py`

```python
def find(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FindForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        search = run_search(request.user, **form.cleaned_data)
        return redirect("search_detail", pk=search.pk)
    return render(request, "recipes/find.html", {"form": form, "profile": profile})
```

- All the work is in the service.
- Redirect to the saved result.

### Open one result

`recipes/views.py`

```python
def search_detail(request, pk):
    search = get_object_or_404(FoodSearch, pk=pk, owner=request.user)
    return render(request, "recipes/search_detail.html", {"result": search})
```

- Only the owner can open it.
- Other users get a 404 page.

## Expected output

- After Find recipes you go to a saved result page
- History lists every search with its best recipe
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: recipes_foodsearch` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Use `request.user.searches`, not `FoodSearch.objects.all()`. |
| An old result links to a deleted recipe | This can happen, because the result is a snapshot. The link shows a 404 page. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save the diet with each search?

   <details><summary>Answer</summary>The user may change the profile later, but the old result must stay clear.</details>

3. Why is the logic in a service and not in the view?

   <details><summary>Answer</summary>So the API can use the same function.</details>

---

Next: [Part 16](../part-16/README.md)
