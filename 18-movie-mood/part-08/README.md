# Part 08: Forms: add a film

**Project:** Movie Mood Recommendation App | **Day 8 of 21** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add a film with a safe, checked form.

After this part you can:

- Create a ModelForm
- Handle GET and POST in one view
- Protect a form with a CSRF token

## The idea in simple words

To show a film in the hall, you fill a paper: title, language, length. The manager checks the paper. Only a complete paper goes on the list.

- **ModelForm:** A form that Django builds from a model.
- **GET and POST:** GET asks to see a page. POST sends data to be saved.
- **CSRF token:** A secret value that proves the form came from your own website.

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

Open http://127.0.0.1:8000/movies/add/ in your browser.

## Build it yourself, step by step

1. Create `movies/forms.py` with `MovieForm`.
2. Show the moods as checkboxes and join them in `clean_moods`.
3. Write the `movie_create` view.
4. Add `movies/add/` to `urls.py`.
5. Create `form.html` and `_fields.html`.
6. Add an Add film button on the list page.

## Files in this part

| File | Status |
|---|---|
| `movies/forms.py` | new |
| `movies/static/movies/style.css` | changed |
| `movies/templates/movies/_fields.html` | new |
| `movies/templates/movies/form.html` | new |
| `movies/templates/movies/movie_list.html` | changed |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### The form class

`movies/forms.py`

```python
class MovieForm(BootstrapMixin, forms.ModelForm):
    moods = forms.MultipleChoiceField(choices=MOODS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Movie
        fields = [
            "title", "genre", "moods", "language", "minutes", "year", "description",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
```

- Only the listed `fields` appear.
- `moods` is changed from a text box to checkboxes.

### Many boxes become one text

`movies/forms.py`

```python
def clean_moods(self):
    return ", ".join(self.cleaned_data["moods"])
```

- The ticked boxes arrive as a list.
- We save them as `funny, relaxing` in one column.

### Show, check, save

`movies/views.py`

```python
def movie_create(request):
    form = MovieForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        return redirect("movie_detail", pk=movie.pk)
    context = {"form": form, "heading": "Add a film"}
    return render(request, "movies/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

## Expected output

- The form shows seven fields, with checkboxes for moods
- Saving opens the new film's page
- A film without a title, mood or length is not accepted

![Part 8 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `CSRF verification failed` | Add `{% csrf_token %}` inside the form tag. |
| Nothing is saved | Check that the form has `method="post"`. |
| Form has no style | Check that `BootstrapMixin` is written before `forms.ModelForm`. |

## Quick quiz

1. Which method is used to send form data for saving?

   <details><summary>Answer</summary>POST</details>

2. What does is_valid() do?

   <details><summary>Answer</summary>It checks all fields and collects the errors.</details>

3. Why redirect after saving?

   <details><summary>Answer</summary>So a page refresh does not send the form again.</details>

---

Next: [Part 09](../part-09/README.md)
