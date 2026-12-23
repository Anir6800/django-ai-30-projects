# Part 09: Edit, delete and validation

**Project:** Pet Care Assistant | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check the birthday and the weight.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Saved` shown on the next page.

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

Open http://127.0.0.1:8000/pets/ in your browser.

## Build it yourself, step by step

1. Add `clean_birth_date` and `clean_weight` to `PetForm`.
2. Write the `pet_update` and `pet_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `pets/forms.py` | changed |
| `pets/templates/pets/base.html` | changed |
| `pets/templates/pets/confirm_delete.html` | new |
| `pets/templates/pets/pet_detail.html` | changed |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### Your own rule

`pets/forms.py`

```python
def clean_birth_date(self):
    birth_date = self.cleaned_data["birth_date"]
    today = timezone.localdate()
    if birth_date > today:
        raise forms.ValidationError("The birthday cannot be in the future.")
    if birth_date.year < today.year - 60:
        raise forms.ValidationError("Please check the year.")
    return birth_date
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing pet

`pets/views.py`

```python
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    form = PetForm(request.POST or None, instance=pet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Pet updated.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Edit pet"}
    return render(request, "pets/form.html", context)
```

- `instance=pet` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`pets/views.py`

```python
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    if request.method == "POST":
        pet.delete()
        messages.success(request, "Pet deleted.")
        return redirect("pet_list")
    return render(request, "pets/confirm_delete.html", {"object": pet})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A birthday in the future shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second pet | Pass `instance=pet` to the form. |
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
