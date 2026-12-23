# Part 12: Watchlist and ratings

**Project:** Movie Mood Recommendation App | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users save films for later, mark them as watched and give stars.

After this part you can:

- Connect users and films with a middle table
- Allow only one row per user and film
- Check two form fields together

## The idea in simple words

Your friends tell you about good films, and you write them on a page. After you watch one, you tick it and add stars. The WatchItem table is that page, one for every user.

- **Middle table:** Connects two tables. One user has many films, and one film has many users.
- **UniqueConstraint:** The database refuses a second row for the same user and film.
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

Open http://127.0.0.1:8000/movies/1/ in your browser.

## Build it yourself, step by step

1. Create the `WatchItem` model and migrate.
2. Write `WatchForm` with a `clean` method.
3. Write the list, save and delete views and their URLs.
4. Add the form to the film page.
5. Create `watchlist.html`.
6. Add Watchlist to the menu.

## Files in this part

| File | Status |
|---|---|
| `movies/admin.py` | changed |
| `movies/forms.py` | changed |
| `movies/migrations/0003_watchitem.py` | new |
| `movies/models.py` | changed |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/movie_detail.html` | changed |
| `movies/templates/movies/watchlist.html` | new |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### One row for each user and film

`movies/models.py`

```python
constraints = [
    models.UniqueConstraint(fields=["owner", "movie"], name="one_row_per_movie"),
]
```

- The database itself checks this rule.
- Even a mistake in a view cannot break it.

### A rule for two fields

`movies/forms.py`

```python
class WatchForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = WatchItem
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "watched":
            raise forms.ValidationError("You can rate a film only after you watch it.")
        return data
```

- `clean()` runs after the single fields are checked.
- A rating needs the status watched.

### Change or create

`movies/views.py`

```python
def watch_save(request, pk):
    movie = get_object_or_404(Movie.objects.visible_to(request.user), pk=pk)
    item = WatchItem.objects.filter(owner=request.user, movie=movie).first()
    item = item or WatchItem(owner=request.user, movie=movie)
    form = WatchForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your watchlist is updated.")
        return redirect("watchlist")
    return render(request, "movies/form.html", {"form": form, "heading": movie.title})
```

- `first()` gives the old row or None.
- The owner is always the logged-in user.

## Expected output

- Every film page has a status and a rating
- Watchlist shows your films and stars
- Rating a film that is not watched shows an error

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `UNIQUE constraint failed` | Find the old row first and change it. Do not always create a new one. |
| The rating is lost | Pass `instance=item` to the form. |
| `KeyError: 'rating'` | In `clean()` use `data.get`, because a wrong field is missing. |

## Quick quiz

1. Why do we need a table between User and Movie?

   <details><summary>Answer</summary>One user has many films and one film has many users.</details>

2. What does UniqueConstraint do?

   <details><summary>Answer</summary>It stops a second row for the same user and film.</details>

3. When do we use clean() and not clean_rating()?

   <details><summary>Answer</summary>When the rule needs two or more fields.</details>

---

Next: [Part 13](../part-13/README.md)
