# Part 11: Private data for each user

**Project:** Pet Care Assistant | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every pet to its owner, so users can see and change only their own pets.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many pets.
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

Open http://127.0.0.1:8000/pets/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Pet`.
2. Add `PetQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `pet_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My pet or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `pets/admin.py` | changed |
| `pets/management/commands/seed_demo.py` | changed |
| `pets/migrations/0002_pet_owner.py` | new |
| `pets/models.py` | changed |
| `pets/templates/pets/pet_detail.html` | changed |
| `pets/templates/pets/pet_list.html` | changed |
| `pets/views.py` | changed |

## Code explained

### One rule, used everywhere

`pets/models.py`

```python
class PetQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample pets (no owner) plus the user's own pets."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample pets.
- Every page uses this same rule.

### Save the owner

`pets/views.py`

```python
def pet_create(request):
    form = PetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        pet = form.save(commit=False)
        pet.owner = request.user
        pet.save()
        messages.success(request, "Pet added.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Add a pet"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`pets/views.py`

```python
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    form = PetForm(request.POST or None, instance=pet)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the pet exists.

## Expected output

- Sample pets have a grey badge
- Your own pet has a green badge and Edit/Delete buttons
- Another user cannot open your pet

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample pets have no owner. |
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
