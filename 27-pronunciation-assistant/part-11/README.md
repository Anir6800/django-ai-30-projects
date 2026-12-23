# Part 11: Private data for each user

**Project:** AI Language Pronunciation Assistant | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every phrase to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey to the user
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** A link from each row to one user. One user can have many phrases.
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

Open http://127.0.0.1:8000/phrases/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Phrase`.
2. Add `PhraseQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `phrase_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My phrase or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `speaking/admin.py` | changed |
| `speaking/management/commands/seed_demo.py` | changed |
| `speaking/migrations/0002_phrase_owner.py` | new |
| `speaking/models.py` | changed |
| `speaking/templates/speaking/phrase_detail.html` | changed |
| `speaking/templates/speaking/phrase_list.html` | changed |
| `speaking/views.py` | changed |

## Code explained

### One rule, used everywhere

`speaking/models.py`

```python
class PhraseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample phrases (no owner) plus the user's own phrases."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample phrases.
- Every page uses this same rule.

### Save the owner

`speaking/views.py`

```python
def phrase_create(request):
    form = PhraseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phrase = form.save(commit=False)
        phrase.owner = request.user
        phrase.save()
        messages.success(request, "Phrase added.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Add a phrase"}
    return render(request, "speaking/form.html", context)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`speaking/views.py`

```python
def phrase_update(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk, owner=request.user)
    form = PhraseForm(request.POST or None, instance=phrase)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the phrase exists.

## Expected output

- Sample phrases have a grey badge
- Your own phrase has a green badge and Edit/Delete buttons
- Another user cannot open your phrase

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample phrases have no owner. |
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
