# Part 11: Private data for each user

**Project:** Weather-Based Outfit Recommender | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every item to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

In a hostel, everyone may use the raincoats near the door. But the clothes in your own locker are yours. Nobody else can open your locker.

- **ForeignKey:** A link from one table to another. One user can have many items.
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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `ClothingItem`.
2. Add `ClothingItemQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `item_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My item or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `outfits/admin.py` | changed |
| `outfits/management/commands/seed_demo.py` | changed |
| `outfits/migrations/0002_item_owner.py` | new |
| `outfits/models.py` | changed |
| `outfits/templates/outfits/item_detail.html` | changed |
| `outfits/templates/outfits/item_list.html` | changed |
| `outfits/views.py` | changed |

## Code explained

### One rule, used everywhere

`outfits/models.py`

```python
class ClothingItemQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample items (no owner) plus the user's own items."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample items.
- Every page uses this same rule.

### Save the owner

`outfits/views.py`

```python
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`outfits/views.py`

```python
def item_update(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk, owner=request.user)
    form = ItemForm(request.POST or None, instance=item)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the item exists.

## Expected output

- Sample items have a grey badge
- Your own item has a green badge and Edit/Delete buttons
- Another user cannot open your item

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample items have no owner. |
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
