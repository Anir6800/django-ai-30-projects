# Part 09: Edit, delete and validation

**Project:** Image-Based Plant Identifier | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that the care tips are long enough to be useful.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `plant updated` shown on the next page.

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

Open http://127.0.0.1:8000/plants/ in your browser.

## Build it yourself, step by step

1. Add `clean_care` to `PlantForm`.
2. Write the `plant_update` and `plant_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `plantid/forms.py` | changed |
| `plantid/templates/plantid/base.html` | changed |
| `plantid/templates/plantid/confirm_delete.html` | new |
| `plantid/templates/plantid/plant_detail.html` | changed |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |

## Code explained

### Your own rule

`plantid/forms.py`

```python
def clean_care(self):
    text = self.cleaned_data["care"].strip()
    if len(text) < 20:
        raise forms.ValidationError("Please write at least 20 characters.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing plant

`plantid/views.py`

```python
def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    form = PlantForm(request.POST or None, instance=plant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plant updated.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Edit plant"}
```

- `instance=plant` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`plantid/views.py`

```python
def plant_delete(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    if request.method == "POST":
        plant.delete()
        messages.success(request, "Plant deleted.")
        return redirect("plant_list")
    return render(request, "plantid/confirm_delete.html", {"object": plant})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- Very short care tips show an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second plant | Pass `instance=plant` to the form. |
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
