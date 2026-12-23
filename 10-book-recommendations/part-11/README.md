# Part 11: Private data for each user

**Project:** AI Book Recommendation Platform | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every book to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

The books in the reading hall are for everyone. But the books in your own bag are yours. Nobody may open your bag, and you cannot write in the library's books.

- **ForeignKey:** A link from one table to another. One user can have many books.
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

Open http://127.0.0.1:8000/books/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Book`.
2. Add `BookQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `book_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My book or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `books/admin.py` | changed |
| `books/management/commands/seed_demo.py` | changed |
| `books/migrations/0002_book_owner.py` | new |
| `books/models.py` | changed |
| `books/templates/books/book_detail.html` | changed |
| `books/templates/books/book_list.html` | changed |
| `books/views.py` | changed |

## Code explained

### One rule, used everywhere

`books/models.py`

```python
class BookQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample books (no owner) plus the user's own books."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample books.
- Every page uses this same rule.

### Save the owner

`books/views.py`

```python
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, "Book added.")
        return redirect("book_detail", pk=book.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`books/views.py`

```python
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    form = BookForm(request.POST or None, instance=book)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the book exists.

## Expected output

- Sample books have a grey badge
- Your own book has a green badge and Edit/Delete buttons
- Another user cannot open your book

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample books have no owner. |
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
