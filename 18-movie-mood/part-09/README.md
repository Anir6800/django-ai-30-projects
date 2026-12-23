# Part 09: Edit, delete and validation

**Project:** Movie Mood Recommendation App | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every film has a useful description.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

A cinema manager adds a film, corrects a wrong start time, and removes the film when its last show is over. Before she removes a poster, she checks the name once more.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Film updated` shown on the next page.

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

Open http://127.0.0.1:8000/movies/ in your browser.

## Build it yourself, step by step

1. Add `clean_description` to `MovieForm`.
2. Write the `movie_update` and `movie_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `movies/forms.py` | changed |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/confirm_delete.html` | new |
| `movies/templates/movies/movie_detail.html` | changed |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### Your own rule

`movies/forms.py`

```python
def clean_description(self):
    text = self.cleaned_data["description"].strip()
    if len(text) < 30:
        raise forms.ValidationError("Please describe the film in at least 30 characters.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing film

`movies/views.py`

```python
def movie_update(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = MovieForm(request.POST or None, instance=movie)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Film updated.")
        return redirect("movie_detail", pk=movie.pk)
    return render(request, "movies/form.html", {"form": form, "heading": "Edit film"})
```

- `instance=movie` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`movies/views.py`

```python
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        movie.delete()
        messages.success(request, "Film deleted.")
        return redirect("movie_list")
    return render(request, "movies/confirm_delete.html", {"object": movie})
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
| Editing creates a second film | Pass `instance=movie` to the form. |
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
