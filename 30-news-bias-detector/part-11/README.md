# Part 11: Private data for each user

**Project:** AI News Summary and Bias Detector | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every article to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey to the user
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** A link from each row to one user. One user can have many articles.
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

Open http://127.0.0.1:8000/articles/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Article`.
2. Add `ArticleQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `article_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My article or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `news/admin.py` | changed |
| `news/management/commands/seed_demo.py` | changed |
| `news/migrations/0002_article_owner.py` | new |
| `news/models.py` | changed |
| `news/templates/news/article_detail.html` | changed |
| `news/templates/news/article_list.html` | changed |
| `news/views.py` | changed |

## Code explained

### One rule, used everywhere

`news/models.py`

```python
class ArticleQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample articles (no owner) plus the user's own articles."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample articles.
- Every page uses this same rule.

### Save the owner

`news/views.py`

```python
def article_create(request):
    form = ArticleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        article = form.save(commit=False)
        article.owner = request.user
        article.save()
        messages.success(request, "Article added.")
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Add an article"}
    return render(request, "news/form.html", context)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`news/views.py`

```python
def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk, owner=request.user)
    form = ArticleForm(request.POST or None, instance=article)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the article exists.

## Expected output

- Sample articles have a grey badge
- Your own article has a green badge and Edit/Delete buttons
- Another user cannot open your article

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample articles have no owner. |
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
