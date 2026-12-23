# Part 11: Private data for each user

**Project:** AI Travel Day Planner | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every place to its owner, so users can see and change only their own places.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many places.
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

Open http://127.0.0.1:8000/places/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Place`.
2. Add `PlaceQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `place_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My place or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `travel/admin.py` | changed |
| `travel/management/commands/seed_demo.py` | changed |
| `travel/migrations/0002_place_owner.py` | new |
| `travel/models.py` | changed |
| `travel/templates/travel/place_detail.html` | changed |
| `travel/templates/travel/place_list.html` | changed |
| `travel/views.py` | changed |

## Code explained

### One rule, used everywhere

`travel/models.py`

```python
class PlaceQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample places (no owner) plus the user's own places."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample places.
- Every page uses this same rule.

### Save the owner

`travel/views.py`

```python
def place_create(request):
    form = PlaceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        place = form.save(commit=False)
        place.owner = request.user
        place.save()
        messages.success(request, "Place added.")
        return redirect("place_detail", pk=place.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`travel/views.py`

```python
def place_update(request, pk):
    place = get_object_or_404(Place, pk=pk, owner=request.user)
    form = PlaceForm(request.POST or None, instance=place)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the place exists.

## Expected output

- Sample places have a grey badge
- Your own place has a green badge and Edit/Delete buttons
- Another user cannot open your place

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample places have no owner. |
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
