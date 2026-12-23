# Part 11: Only you can read your journal

**Project:** Mental Wellness Journal | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every entry to its owner, so nobody else can read it, not even staff in the admin.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many entries.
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

Open http://127.0.0.1:8000/entries/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Entry`.
2. Add `EntryQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `entry_create`.
5. Use `owner=request.user` in edit and delete.
6. Hide private entries in the admin.

## Files in this part

| File | Status |
|---|---|
| `journal/admin.py` | changed |
| `journal/management/commands/seed_demo.py` | changed |
| `journal/migrations/0002_entry_owner.py` | new |
| `journal/models.py` | changed |
| `journal/templates/journal/entry_detail.html` | changed |
| `journal/templates/journal/entry_list.html` | changed |
| `journal/views.py` | changed |

## Code explained

### One rule, used everywhere

`journal/models.py`

```python
class EntryQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Users see only their own entries. Guests see only the invented samples."""
        if user.is_authenticated:
            return self.filter(owner=user)
        return self.filter(owner=None)
```

- Logged-in users get only their own entries.
- Guests see only the invented samples.
- Every page uses this same rule.

### Save the owner

`journal/views.py`

```python
entry = form.save(commit=False)
entry.owner = request.user
entry.save()
messages.success(request, "Entry added.")
return redirect("entry_detail", pk=entry.pk)
```

- `commit=False` makes the object but does not save it yet.
- The owner comes from the login, never from the form.

### Close the staff door too

`journal/admin.py`

```python
def get_queryset(self, request):
    """Staff must not read private journals, so only samples are listed."""
    return super().get_queryset(request).filter(owner=None)
```

- The admin lists only sample entries.
- A person with the database file could still read them, because the text is not encrypted.

## Expected output

- Guests see sample entries and a sign-up note
- After login you see only your own entries
- Another user and the admin cannot open your entry

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample entries have no owner. |
| Only the link is hidden | Hiding is not security. Check the owner in the view too. |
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
