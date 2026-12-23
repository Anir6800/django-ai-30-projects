# Part 11: Private data for each user

**Project:** AI Mock Interview Room | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every question to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey to the user
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** A link from each row to one user. One user can have many questions.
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

Open http://127.0.0.1:8000/questions/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Question`.
2. Add `QuestionQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `question_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My question or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `interview/admin.py` | changed |
| `interview/management/commands/seed_demo.py` | changed |
| `interview/migrations/0002_question_owner.py` | new |
| `interview/models.py` | changed |
| `interview/templates/interview/question_detail.html` | changed |
| `interview/templates/interview/question_list.html` | changed |
| `interview/views.py` | changed |

## Code explained

### One rule, used everywhere

`interview/models.py`

```python
class QuestionQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample questions (no owner) plus the user's own questions."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample questions.
- Every page uses this same rule.

### Save the owner

`interview/views.py`

```python
def question_create(request):
    form = QuestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        question = form.save(commit=False)
        question.owner = request.user
        question.save()
        messages.success(request, "Question added.")
        return redirect("question_detail", pk=question.pk)
    context = {"form": form, "heading": "Add a question"}
    return render(request, "interview/form.html", context)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`interview/views.py`

```python
def question_update(request, pk):
    question = get_object_or_404(Question, pk=pk, owner=request.user)
    form = QuestionForm(request.POST or None, instance=question)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the question exists.

## Expected output

- Sample questions have a grey badge
- Your own question has a green badge and Edit/Delete buttons
- Another user cannot open your question

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample questions have no owner. |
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
