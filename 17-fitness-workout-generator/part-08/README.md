# Part 08: Forms: add an exercise

**Project:** AI Fitness Workout Generator | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add an exercise with a safe, checked form.

After this part you can:

- Create a ModelForm
- Handle GET and POST in one view
- Protect a form with a CSRF token

## The idea in simple words

A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.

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

Open http://127.0.0.1:8000/exercises/add/ in your browser.

## Build it yourself, step by step

1. Create `fitness/forms.py` with `ExerciseForm`.
2. Write the `exercise_create` view.
3. Add `exercises/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the list page.

## Files in this part

| File | Status |
|---|---|
| `fitness/forms.py` | new |
| `fitness/static/fitness/style.css` | changed |
| `fitness/templates/fitness/_fields.html` | new |
| `fitness/templates/fitness/exercise_list.html` | changed |
| `fitness/templates/fitness/form.html` | new |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### The form class

`fitness/forms.py`

```python
class ExerciseForm(BootstrapMixin, forms.ModelForm):
    avoid_for = forms.MultipleChoiceField(
        label="Leave out when this is sore", choices=Exercise.LIMITS, required=False,
        widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Exercise
        fields = [
            "name", "muscle", "level", "equipment",
            "minutes", "low_impact", "avoid_for", "how_to",
        ]
        widgets = {"how_to": forms.Textarea(attrs={"rows": 3})}
```

- `avoid_for` becomes a group of checkboxes.
- Only the listed `fields` appear.

### Show, check, save

`fitness/views.py`

```python
def exercise_create(request):
    form = ExerciseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        exercise = form.save()
        return redirect("exercise_detail", pk=exercise.pk)
    context = {"form": form, "heading": "Add an exercise"}
    return render(request, "fitness/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`fitness/templates/fitness/form.html`

```html
<form method="post" enctype="multipart/form-data" class="card card-body">
  {% csrf_token %}
  {% include "fitness/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows muscle, level, equipment and sore areas
- Saving opens the new exercise's page
- An empty name shows an error beside the field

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
