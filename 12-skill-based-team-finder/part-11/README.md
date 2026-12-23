# Part 11: Private data for each user

**Project:** Skill-Based Team Finder | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every idea to its owner, so students can see and change only their own ideas.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many project ideas.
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

Open http://127.0.0.1:8000/ideas/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `ProjectIdea`.
2. Add `IdeaQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `idea_create` and call `save_m2m()`.
5. Use `owner=request.user` in edit and delete.
6. Show a My idea or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `teams/admin.py` | changed |
| `teams/management/commands/seed_demo.py` | changed |
| `teams/migrations/0002_idea_owner.py` | new |
| `teams/models.py` | changed |
| `teams/templates/teams/idea_detail.html` | changed |
| `teams/templates/teams/idea_list.html` | changed |
| `teams/views.py` | changed |

## Code explained

### One rule, used everywhere

`teams/models.py`

```python
class IdeaQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample ideas (no owner) plus the user's own ideas."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample ideas.
- Every page uses this same rule.

### Save the owner

`teams/views.py`

```python
def idea_create(request):
    form = IdeaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        idea = form.save(commit=False)
        idea.owner = request.user
        idea.save()
        form.save_m2m()
        messages.success(request, "Idea added.")
        return redirect("idea_detail", pk=idea.pk)
```

- `commit=False` makes the object but does not save it yet.
- The owner comes from the login, never from the form.
- `save_m2m()` saves the ticked skills afterwards.

### Block other users

`teams/views.py`

```python
def idea_update(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    form = IdeaForm(request.POST or None, instance=idea)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the idea exists.

## Expected output

- Sample ideas have a grey badge
- Your own idea has a green badge and Edit/Delete buttons
- Another user cannot open your idea

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The ticked skills are not saved | Call `form.save_m2m()` after `idea.save()`. |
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
