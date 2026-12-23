# Part 11: Private posts for each user

**Project:** Image Caption and Hashtag Maker | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every post to its owner, so users can see and change only their own posts.

After this part you can:

- Add a ForeignKey to the user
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

Open http://127.0.0.1:8000/posts/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Post`.
2. Add `PostQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `post_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My post or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `captions/admin.py` | changed |
| `captions/management/commands/seed_demo.py` | changed |
| `captions/migrations/0002_post_owner.py` | new |
| `captions/models.py` | changed |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/templates/captions/post_list.html` | changed |
| `captions/views.py` | changed |

## Code explained

### One rule, used everywhere

`captions/models.py`

```python
class PostQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample posts (no owner) plus the user's own posts."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample posts.
- Every page uses this same rule.

### Save the owner

`captions/views.py`

```python
def post_create(request):
    form = PostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, "Post added.")
        return redirect("post_detail", pk=post.pk)
    context = {"form": form, "heading": "Add a post"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`captions/views.py`

```python
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    form = PostForm(request.POST or None, instance=post)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the post exists.

## Expected output

- Sample posts have a grey badge
- Your own post has a green badge and Edit/Delete buttons
- Another user cannot open your post

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample posts have no owner. |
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
