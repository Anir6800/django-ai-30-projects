# Part 11: Private notes for each user

**Project:** Plant Disease Identifier | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every new disease note to its owner, so users can see and change only their own notes.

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

Open http://127.0.0.1:8000/diseases/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Disease`.
2. Add `DiseaseQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `disease_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My note badge.

## Files in this part

| File | Status |
|---|---|
| `plantcare/admin.py` | changed |
| `plantcare/management/commands/seed_demo.py` | changed |
| `plantcare/migrations/0002_disease_owner.py` | new |
| `plantcare/models.py` | changed |
| `plantcare/templates/plantcare/disease_detail.html` | changed |
| `plantcare/templates/plantcare/disease_list.html` | changed |
| `plantcare/views.py` | changed |

## Code explained

### One rule, used everywhere

`plantcare/models.py`

```python
class DiseaseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared diseases (no owner) plus the user's own notes."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only the shared diseases.
- Every page uses this same rule.

### Save the owner

`plantcare/views.py`

```python
def disease_create(request):
    form = DiseaseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        disease = form.save(commit=False)
        disease.owner = request.user
        disease.save()
        messages.success(request, "Disease added.")
        return redirect("disease_detail", pk=disease.pk)
    context = {"form": form, "heading": "Add a disease"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`plantcare/views.py`

```python
def disease_update(request, pk):
    disease = get_object_or_404(Disease, pk=pk, owner=request.user)
    form = DiseaseForm(request.POST or None, instance=disease)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the note exists.

## Expected output

- Your own disease has a My note badge and Edit/Delete buttons
- Shared diseases have no Edit button
- Another user cannot open your note

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because shared diseases have no owner. |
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
