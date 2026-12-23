# Part 09: Edit, delete and validation

**Project:** AI Fitness Workout Generator | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and stop exercises that are too long or not explained.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Exercise updated` shown on the next page.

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

Open http://127.0.0.1:8000/exercises/ in your browser.

## Build it yourself, step by step

1. Add `clean_minutes` and `clean_how_to` to `ExerciseForm`.
2. Write the `exercise_update` and `exercise_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `fitness/forms.py` | changed |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/confirm_delete.html` | new |
| `fitness/templates/fitness/exercise_detail.html` | changed |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### Your own rule

`fitness/forms.py`

```python
def clean_minutes(self):
    minutes = self.cleaned_data["minutes"]
    if not 1 <= minutes <= 10:
        raise forms.ValidationError("Use 1 to 10 minutes, so it fits into a plan.")
    return minutes
```

- The name must be `clean_` plus the field name.
- Python can check two limits at once: `1 <= minutes <= 10`.
- Always return the cleaned value.

### Edit an existing exercise

`fitness/views.py`

```python
def exercise_update(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    form = ExerciseForm(request.POST or None, instance=exercise)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Exercise updated.")
        return redirect("exercise_detail", pk=exercise.pk)
    context = {"form": form, "heading": "Edit exercise"}
    return render(request, "fitness/form.html", context)
```

- `instance=exercise` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`fitness/views.py`

```python
def exercise_delete(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    if request.method == "POST":
        exercise.delete()
        messages.success(request, "Exercise deleted.")
        return redirect("exercise_list")
    return render(request, "fitness/confirm_delete.html", {"object": exercise})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- An exercise with 60 minutes shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second exercise | Pass `instance=exercise` to the form. |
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
