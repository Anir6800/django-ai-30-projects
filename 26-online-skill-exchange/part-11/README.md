# Part 11: Owners and approval

**Project:** Online Skill Exchange | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every new skill to the student who added it, and show it to others only after approval.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Let a teacher approve new content

## The idea in simple words

Think of a college magazine. Anyone can hand in an article, but only the writer and the editor can see it until the editor says yes.

- **ForeignKey:** A link from one table to another. One user can add many skills.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Moderation:** A trusted person checks new content before everyone sees it.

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

Open http://127.0.0.1:8000/skills/ in your browser.

## Build it yourself, step by step

1. Add the `owner` and `is_approved` fields to `Skill`.
2. Add `SkillQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`, then run `seed_demo` again.
4. Set the owner in `skill_create`.
5. Check the owner in edit and delete.
6. Approve a new skill in the admin panel.

## Files in this part

| File | Status |
|---|---|
| `exchange/admin.py` | changed |
| `exchange/management/commands/seed_demo.py` | changed |
| `exchange/migrations/0002_skill_owner.py` | new |
| `exchange/models.py` | changed |
| `exchange/templates/exchange/skill_detail.html` | changed |
| `exchange/templates/exchange/skill_list.html` | changed |
| `exchange/views.py` | changed |

## Code explained

### One rule, used everywhere

`exchange/models.py`

```python
class SkillQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Approved skills plus the user's own new skills."""
        if user.is_authenticated:
            return self.filter(Q(is_approved=True) | Q(owner=user))
        return self.filter(is_approved=True)
```

- `Q(...) | Q(...)` means OR.
- Guests see only approved skills.
- Every page uses this same rule.

### Save the owner

`exchange/views.py`

```python
skill = form.save(commit=False)
skill.owner = request.user
skill.save()
messages.success(request, "Skill added. A teacher will check it soon.")
return redirect("skill_detail", pk=skill.pk)
```

- `commit=False` makes the object but does not save it yet.
- The owner comes from the login, never from the form.

### Block other users

`exchange/views.py`

```python
def skill_update(request, pk):
    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)
    form = SkillForm(request.POST or None, instance=skill)
```

- The search includes `owner=request.user`.
- Approved skills cannot be changed, because others use them.

## Expected output

- Your new skill has a yellow Waiting for approval badge
- Another user cannot see it
- After approval in the admin, everyone can see it

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| All sample skills disappeared | Run `python manage.py seed_demo` again. It approves the samples. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| `no such column: owner_id` | Run `makemigrations` and `migrate`. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Why do we approve new skills?

   <details><summary>Answer</summary>To stop wrong, double or rude content before everyone sees it.</details>

---

Next: [Part 12](../part-12/README.md)
