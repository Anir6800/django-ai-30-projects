# Part 11: Private plants for each user

**Project:** Image-Based Plant Identifier | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every new plant to its owner, so users can see and change only their own plants.

After this part you can:

- Add an owner to a model
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** The user who created the row. We save it with a ForeignKey.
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

Open http://127.0.0.1:8000/plants/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Plant`.
2. Add `PlantQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `plant_create`.
5. Use `owner=request.user` in edit and delete.
6. Show an Added by me badge.

## Files in this part

| File | Status |
|---|---|
| `plantid/admin.py` | changed |
| `plantid/management/commands/seed_demo.py` | changed |
| `plantid/migrations/0002_plant_owner.py` | new |
| `plantid/models.py` | changed |
| `plantid/templates/plantid/plant_detail.html` | changed |
| `plantid/templates/plantid/plant_list.html` | changed |
| `plantid/views.py` | changed |

## Code explained

### One rule, used everywhere

`plantid/models.py`

```python
class PlantQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared plants (no owner) plus the user's own plants."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only the shared plants.
- Every page uses this same rule.

### Save the owner

`plantid/views.py`

```python
def plant_create(request):
    form = PlantForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plant = form.save(commit=False)
        plant.owner = request.user
        plant.save()
        messages.success(request, "Plant added.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Add a plant"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`plantid/views.py`

```python
def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)
    form = PlantForm(request.POST or None, instance=plant)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the plant exists.

## Expected output

- Your own plant has an Added by me badge and Edit/Delete buttons
- Shared plants have no Edit button
- Another user cannot open your plant

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because shared plants have no owner. |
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
