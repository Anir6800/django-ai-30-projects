# Part 15: Save the shopping list and tick items

**Project:** Digital Recipe Notebook | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save the week's list, tick what you bought and keep old lists.

After this part you can:

- Save a list with many items
- Read many checkboxes from one form
- Use a database transaction

## The idea in simple words

At home the plan on the fridge can change. But when you go to the shop, you take a written slip in your hand. The slip stays the same and you tick each line.

- **Snapshot:** A saved copy that does not change when the plan changes.
- **getlist:** Reads all ticked boxes that have the same name.
- **Transaction:** All rows are saved, or none of them. No half lists.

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

Open http://127.0.0.1:8000/plan/ in your browser.

## Build it yourself, step by step

1. Create the `ShoppingList` and `ShoppingItem` models and migrate.
2. Write `save_list` and `save_ticks`.
3. Add the four views and URLs.
4. Add a Save this list button to the plan page.
5. Create the list and detail pages.
6. Add Shopping to the menu.

## Files in this part

| File | Status |
|---|---|
| `notebook/admin.py` | changed |
| `notebook/migrations/0004_shopping_list.py` | new |
| `notebook/models.py` | changed |
| `notebook/services/shopping.py` | changed |
| `notebook/templates/notebook/base.html` | changed |
| `notebook/templates/notebook/plan.html` | changed |
| `notebook/templates/notebook/shopping_detail.html` | new |
| `notebook/templates/notebook/shopping_list.html` | new |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### Save list and items together

`notebook/services/shopping.py`

```python
def save_list(user, plan):
    """Saves the list of one week, so it does not change while you are in the shop."""
    with transaction.atomic():
        saved = ShoppingList.objects.create(owner=user, week=plan["start"])
        ShoppingItem.objects.bulk_create(
            ShoppingItem(shopping_list=saved, name=row["name"], amount=row["amount"])
            for row in plan["items"]
        )
    return saved
```

- `atomic()` cancels everything if one step fails.
- `bulk_create` saves all items with one query.

### Save the ticks

`notebook/services/shopping.py`

```python
def save_ticks(shopping_list, item_ids):
    ids = {int(value) for value in item_ids if value.isdecimal()}
    shopping_list.items.exclude(pk__in=ids).update(done=False)
    shopping_list.items.filter(pk__in=ids).update(done=True)
    shopping_list.finished = not shopping_list.items.filter(done=False).exists()
    shopping_list.save()
```

- Browsers send only the ticked boxes.
- We search only inside this list, so nobody can tick another user's item.

### One page for show and save

`notebook/views.py`

```python
def shopping_detail(request, pk):
    shopping = get_object_or_404(ShoppingList, pk=pk, owner=request.user)
    if request.method == "POST":
        save_ticks(shopping, request.POST.getlist("done"))
        messages.success(request, "Ticks saved.")
        return redirect("shopping_detail", pk=pk)
    return render(request, "notebook/shopping_detail.html", {"shopping": shopping})
```

- Only the owner can open the list.
- `getlist` returns every ticked number.

## Expected output

- Save this list opens a page with checkboxes
- Ticked items get a line through them
- When all items are ticked, the list is Finished

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: notebook_shoppinglist` | Run `makemigrations` and `migrate`. |
| Only one tick is saved | Use `request.POST.getlist("done")`, not `get`. |
| The saved list does not change after a new meal | This is expected. It is a snapshot. Save a new list. |

## Quick quiz

1. Which boxes does a browser send?

   <details><summary>Answer</summary>Only the ticked ones.</details>

2. What does transaction.atomic do?

   <details><summary>Answer</summary>It saves everything or nothing.</details>

3. Why do we save a copy of the list?

   <details><summary>Answer</summary>So it does not change while the user is shopping.</details>

---

Next: [Part 16](../part-16/README.md)
