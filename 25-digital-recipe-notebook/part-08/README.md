# Part 08: Forms: add a recipe

**Project:** Digital Recipe Notebook | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add a recipe with a safe, checked form.

After this part you can:

- Create a ModelForm
- Handle GET and POST in one view
- Protect a form with a CSRF token

## The idea in simple words

A form is like a blank recipe card from a cooking class. It has fixed boxes: name, people, time, steps. The teacher checks the card before it goes into the file.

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

Open http://127.0.0.1:8000/recipes/add/ in your browser.

## Build it yourself, step by step

1. Create `notebook/forms.py` with `RecipeForm`.
2. Write the `recipe_create` view.
3. Add `recipes/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add an Add recipe button on the list page.

## Files in this part

| File | Status |
|---|---|
| `notebook/forms.py` | new |
| `notebook/static/notebook/style.css` | changed |
| `notebook/templates/notebook/_fields.html` | new |
| `notebook/templates/notebook/form.html` | new |
| `notebook/templates/notebook/recipe_list.html` | changed |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### The form class

`notebook/forms.py`

```python
class RecipeForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ["title", "meal", "servings", "minutes", "steps"]
        widgets = {"steps": forms.Textarea(attrs={"rows": 6})}
```

- Only the listed `fields` appear.
- `BootstrapMixin` gives every field the Bootstrap look.

### Show, check, save

`notebook/views.py`

```python
def recipe_create(request):
    form = RecipeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recipe = form.save()
        return redirect("recipe_detail", pk=recipe.pk)
    context = {"form": form, "heading": "Add a recipe"}
    return render(request, "notebook/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`notebook/templates/notebook/form.html`

```html
<form method="post" class="card card-body">
  {% csrf_token %}
  {% include "notebook/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows title, meal, servings, minutes and steps
- Saving opens the new recipe's page. Ingredients come on Day 12
- An empty title is not accepted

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
