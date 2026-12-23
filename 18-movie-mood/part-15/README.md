# Part 15: Save results and show history

**Project:** Movie Mood Recommendation App | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every list of films, so users can come back to it on another evening.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Build a history page

## The idea in simple words

A friend tells you six good films. If you do not write them down, you forget five. Our history page is the paper where the names are written.

- **JSONField:** One column that can keep a Python list with titles, scores and reasons.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Snapshot:** The saved list shows the result of that day. It does not change later.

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

Open http://127.0.0.1:8000/pick/ in your browser.

## Build it yourself, step by step

1. Create the `Pick` model and migrate.
2. Write `services/make_pick.py`.
3. Make the `pick` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `movies/admin.py` | changed |
| `movies/migrations/0004_pick.py` | new |
| `movies/models.py` | changed |
| `movies/services/make_pick.py` | new |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/pick.html` | changed |
| `movies/templates/movies/pick_detail.html` | new |
| `movies/templates/movies/pick_list.html` | new |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### One function for the full job

`movies/services/make_pick.py`

```python
def make_pick(user, **wishes):
    movies, source = get_movies(Movie.objects.visible_to(user), wishes)
    watched = user.watchlist.filter(status="watched")
    watched_ids = set(watched.values_list("movie_id", flat=True))
    items = pick_movies(movies, wishes, watched_ids)
    return Pick.objects.create(owner=user, items=items, source=source, **wishes)
```

- Find films, leave out watched ones, score and save.
- `**wishes` carries moods, genre, language and time together.

### A very short view

`movies/views.py`

```python
def pick(request):
    form = PickForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        result = make_pick(request.user, **form.cleaned_data)
        return redirect("pick_detail", pk=result.pk)
    return render(request, "movies/pick.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved result.

### Open one result

`movies/views.py`

```python
def pick_detail(request, pk):
    result = get_object_or_404(Pick, pk=pk, owner=request.user)
    return render(request, "movies/pick_detail.html", {"result": result})
```

- Only the owner can open it.
- Other users get a 404 page.

## Expected output

- After Find films you go to a saved result page
- History lists every result with its best film
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: movies_pick` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Use `request.user.picks`, not `Pick.objects.all()`. |
| An old link opens a 404 page | The film was deleted later. The saved list keeps its name. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why redirect after saving?

   <details><summary>Answer</summary>So a page refresh does not make a second result.</details>

3. Why is the logic in a service and not in the view?

   <details><summary>Answer</summary>So the API can use the same function.</details>

---

Next: [Part 16](../part-16/README.md)
