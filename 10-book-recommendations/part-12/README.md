# Part 12: Reading history and ratings

**Project:** AI Book Recommendation Platform | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users keep a reading list and rate the books they finished.

After this part you can:

- Connect users and books with a middle table
- Allow only one row per user and book
- Check two form fields together

## The idea in simple words

A library card shows which books you took and when. It connects one reader with many books. Our Reading table is that card, with stars added.

- **Middle table:** Connects two tables. One reader has many books, and one book has many readers.
- **UniqueConstraint:** The database refuses a second row for the same user and book.
- **clean():** Checks fields that depend on each other, such as status and rating.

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

Open http://127.0.0.1:8000/books/1/ in your browser.

## Build it yourself, step by step

1. Create the `Reading` model and migrate.
2. Write `ReadingForm` with a `clean` method.
3. Write the list, save and delete views and their URLs.
4. Add the form to the book page.
5. Create `reading_list.html`.
6. Add My reading to the menu.

## Files in this part

| File | Status |
|---|---|
| `books/admin.py` | changed |
| `books/forms.py` | changed |
| `books/migrations/0003_reading.py` | new |
| `books/models.py` | changed |
| `books/templates/books/base.html` | changed |
| `books/templates/books/book_detail.html` | changed |
| `books/templates/books/reading_list.html` | new |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### One row for each user and book

`books/models.py`

```python
constraints = [
    models.UniqueConstraint(fields=["owner", "book"], name="one_row_per_book"),
]
```

- The database itself checks this rule.
- Even a mistake in a view cannot break it.

### A rule for two fields

`books/forms.py`

```python
class ReadingForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reading
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "finished":
            raise forms.ValidationError("You can rate a book only after you finish it.")
        return data
```

- `clean()` runs after the single fields are checked.
- A rating needs the status finished.

### Change or create

`books/views.py`

```python
def reading_save(request, pk):
    book = get_object_or_404(Book.objects.visible_to(request.user), pk=pk)
    reading = Reading.objects.filter(owner=request.user, book=book).first()
    reading = reading or Reading(owner=request.user, book=book)
    form = ReadingForm(request.POST or None, instance=reading)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your reading list is updated.")
        return redirect("reading_list")
    return render(request, "books/form.html", {"form": form, "heading": book.title})
```

- `first()` gives the old row or None.
- The owner is always the logged-in user.

## Expected output

- Every book page has a status and a rating
- My reading shows your books and ratings
- Rating a book that is not finished shows an error

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `UNIQUE constraint failed` | Find the old row first and change it. Do not always create a new one. |
| The rating is lost | Pass `instance=reading` to the form. |
| `self.cleaned_data` has no rating | In `clean()` use `data.get`, because a wrong field is missing. |

## Quick quiz

1. Why do we need a table between User and Book?

   <details><summary>Answer</summary>One user reads many books and one book has many readers.</details>

2. What does UniqueConstraint do?

   <details><summary>Answer</summary>It stops a second row for the same user and book.</details>

3. When do we use clean() and not clean_rating()?

   <details><summary>Answer</summary>When the rule needs two or more fields.</details>

---

Next: [Part 13](../part-13/README.md)
