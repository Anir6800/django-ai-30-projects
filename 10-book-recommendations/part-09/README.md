# Part 09: Edit, delete and validation

**Project:** AI Book Recommendation Platform | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every book has a useful description.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

A librarian adds a card, reads it, corrects a wrong spelling, and removes the card when the book is lost. Before throwing a card away, she checks the title once more.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Book updated` shown on the next page.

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

1. Add `clean_description` to `BookForm`.
2. Write the `book_update` and `book_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `books/forms.py` | changed |
| `books/templates/books/base.html` | changed |
| `books/templates/books/book_detail.html` | changed |
| `books/templates/books/confirm_delete.html` | new |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### Your own rule

`books/forms.py`

```python
def clean_description(self):
    text = self.cleaned_data["description"].strip()
    if len(text) < 30:
        raise forms.ValidationError("Please describe the book in at least 30 characters.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing book

`books/views.py`

```python
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Book updated.")
        return redirect("book_detail", pk=book.pk)
    return render(request, "books/form.html", {"form": form, "heading": "Edit book"})
```

- `instance=book` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`books/views.py`

```python
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Book deleted.")
        return redirect("book_list")
    return render(request, "books/confirm_delete.html", {"object": book})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form with the right moods ticked
- A green message appears after each change
- A short description shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second book | Pass `instance=book` to the form. |
| Field becomes empty after saving | Your `clean_` method must return the value. |
| Deleting works from a plain link | Only delete inside `if request.method == "POST"`. |

## Quick quiz

1. What does CRUD mean?

   <details><summary>Answer</summary>Create, Read, Update, Delete.</details>

2. What does instance= do in a form?

   <details><summary>Answer</summary>It connects the form to an existing row.</details>

3. Why delete only with POST?

   <details><summary>Answer</summary>So a simple link or a web crawler cannot delete data.</details>

---

Next: [Part 10](../part-10/README.md)
