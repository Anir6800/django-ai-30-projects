# Part 11: Private data for each user

**Project:** Fake Product Review Detector | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every review to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many reviews.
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

Open http://127.0.0.1:8000/reviews/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Review`.
2. Add `ReviewQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `review_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a Mine or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `reviews/admin.py` | changed |
| `reviews/management/commands/seed_demo.py` | changed |
| `reviews/migrations/0002_review_owner.py` | new |
| `reviews/models.py` | changed |
| `reviews/templates/reviews/review_detail.html` | changed |
| `reviews/templates/reviews/review_list.html` | changed |
| `reviews/views.py` | changed |

## Code explained

### One rule, used everywhere

`reviews/models.py`

```python
class ReviewQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample reviews (no owner) plus the user's own reviews."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample reviews.
- Every page uses this same rule.

### Save the owner

`reviews/views.py`

```python
def review_create(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.owner = request.user
        review.save()
        messages.success(request, "Review added.")
        return redirect("review_detail", pk=review.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`reviews/views.py`

```python
def review_update(request, pk):
    review = get_object_or_404(Review, pk=pk, owner=request.user)
    form = ReviewForm(request.POST or None, instance=review)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the review exists.

## Expected output

- Sample reviews have a grey badge
- Your own review has a green badge and Edit/Delete buttons
- Another user cannot open your review

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample reviews have no owner. |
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
