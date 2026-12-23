# Part 11: Private data for each user

**Project:** AI Fitness Workout Generator | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every exercise to its owner, so users can change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many exercises.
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

Open http://127.0.0.1:8000/exercises/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Exercise`.
2. Add `ExerciseQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `exercise_create`.
5. Use `owner=request.user` in edit and delete.
6. Show the Edit button only to the owner.

## Files in this part

| File | Status |
|---|---|
| `fitness/admin.py` | changed |
| `fitness/management/commands/seed_demo.py` | changed |
| `fitness/migrations/0002_exercise_owner.py` | new |
| `fitness/models.py` | changed |
| `fitness/templates/fitness/exercise_detail.html` | changed |
| `fitness/templates/fitness/exercise_list.html` | changed |
| `fitness/views.py` | changed |

## Code explained

### One rule, used everywhere

`fitness/models.py`

```python
class ExerciseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Everyone sees the samples. Users also see their own exercises."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only the samples.
- Every page uses this same rule.

### Save the owner

`fitness/views.py`

```python
exercise = form.save(commit=False)
exercise.owner = request.user
exercise.save()
messages.success(request, "Exercise added.")
return redirect("exercise_detail", pk=exercise.pk)
```

- `commit=False` makes the object but does not save it yet.
- The owner comes from the login, never from the form.

### Block other users

`fitness/views.py`

```python
def exercise_update(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk, owner=request.user)
```

- The search includes `owner=request.user`.
- Sample exercises have no owner, so nobody can change them here.

## Expected output

- Your exercise has a blue Mine badge
- Another user cannot see your exercise
- Sample exercises have no Edit button

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample rows have no owner. |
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
