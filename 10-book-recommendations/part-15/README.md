# Part 15: Save suggestions and show history

**Project:** AI Book Recommendation Platform | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every list of suggestions, so readers can come back when they want a new book.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Build a history page

## The idea in simple words

A friend tells you five good books. If you do not write them down, you forget four. Our history page is the paper where the names are written.

- **JSONField:** One column that can keep a Python list with titles, scores and reasons.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Snapshot:** The saved list shows your taste on that day. It does not change later.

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

Open http://127.0.0.1:8000/suggest/ in your browser.

## Build it yourself, step by step

1. Create the `Suggestion` model and migrate.
2. Write `services/suggest.py`.
3. Make the `suggest` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `books/admin.py` | changed |
| `books/migrations/0004_suggestion.py` | new |
| `books/models.py` | changed |
| `books/services/suggest.py` | new |
| `books/templates/books/base.html` | changed |
| `books/templates/books/suggest.html` | changed |
| `books/templates/books/suggestion_detail.html` | new |
| `books/templates/books/suggestion_list.html` | new |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### One function for the full job

`books/services/suggest.py`

```python
def make_suggestion(user, moods=(), genre=""):
    books = Book.objects.visible_to(user)
    if genre:
        books = books.filter(genre=genre)
    readings = user.readings.select_related("book")
    items = recommend(books, readings, moods)
    liked = [reading.book.title for reading in readings if (reading.rating or 0) >= 4]
    note, source = get_note(items, liked[:5])
    return Suggestion.objects.create(
        owner=user, moods=list(moods), genre=genre,
        items=items, note=note, note_source=source,
    )
```

- Read the books and ratings, recommend, explain, save.
- Only books that the user may see are used.

### A very short view

`books/views.py`

```python
def suggest(request):
    form = RecommendForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        suggestion = make_suggestion(request.user, **form.cleaned_data)
        return redirect("suggestion_detail", pk=suggestion.pk)
    return render(request, "books/suggest.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved result.

### Open one result

`books/views.py`

```python
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, owner=request.user)
    return render(request, "books/suggestion_detail.html", {"result": suggestion})
```

- Only the owner can open it.
- Other users get a 404 page.

## Expected output

- After Suggest books you go to a saved result page
- History lists every result with its best book
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: books_suggestion` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Use `request.user.suggestions`, not `Suggestion.objects.all()`. |
| `Object of type set is not JSON serializable` | JSONField needs lists. Use `list(...)` before saving. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why redirect after saving?

   <details><summary>Answer</summary>So a page refresh does not make a second result.</details>

3. Why is the logic in a service and not in the view?

   <details><summary>Answer</summary>So the API can use the same function.</details>

---

Next: [Part 16](../part-16/README.md)
