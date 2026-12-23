# Part 11: Private data for each user

**Project:** Voice Lecture-to-Notes Converter | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every lecture to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey to the user
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** A link from each row to one user. One user can have many lectures.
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

Open http://127.0.0.1:8000/lectures/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Lecture`.
2. Add `LectureQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `lecture_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My lecture or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `lectures/admin.py` | changed |
| `lectures/management/commands/seed_demo.py` | changed |
| `lectures/migrations/0002_lecture_owner.py` | new |
| `lectures/models.py` | changed |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/templates/lectures/lecture_list.html` | changed |
| `lectures/views.py` | changed |

## Code explained

### One rule, used everywhere

`lectures/models.py`

```python
class LectureQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample lectures (no owner) plus the user's own lectures."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample lectures.
- Every page uses this same rule.

### Save the owner

`lectures/views.py`

```python
def lecture_create(request):
    form = LectureForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lecture = form.save(commit=False)
        lecture.owner = request.user
        lecture.save()
        messages.success(request, "Lecture added.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {"form": form, "heading": "Add a lecture"}
    return render(request, "lectures/form.html", context)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`lectures/views.py`

```python
def lecture_update(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    form = LectureForm(request.POST or None, instance=lecture)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the lecture exists.

## Expected output

- Sample lectures have a grey badge
- Your own lecture has a green badge and Edit/Delete buttons
- Another user cannot open your lecture

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample lectures have no owner. |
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
