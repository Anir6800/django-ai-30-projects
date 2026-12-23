# Part 09: Edit, delete and validation

**Project:** AI Travel Day Planner | **Day 9 of 21** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that opening hours and positions make sense.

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

Open http://127.0.0.1:8000/places/ in your browser.

## Build it yourself, step by step

1. Add `clean` to `PlaceForm`.
2. Write the `place_update` and `place_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `travel/forms.py` | changed |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/confirm_delete.html` | new |
| `travel/templates/travel/place_detail.html` | changed |
| `travel/urls.py` | changed |
| `travel/views.py` | changed |

## Code explained

### Your own rules

`travel/forms.py`

```python
def clean(self):
    data = super().clean()
    opens, closes = data.get("opens"), data.get("closes")
    if opens and closes and closes <= opens:
        self.add_error("closes", "Closing time must be after opening time.")
    if data.get("lat") is not None and not -90 <= data["lat"] <= 90:
        self.add_error("lat", "Latitude must be between -90 and 90.")
    if data.get("lng") is not None and not -180 <= data["lng"] <= 180:
        self.add_error("lng", "Longitude must be between -180 and 180.")
    return data
```

- `clean` can compare two fields with each other.
- `add_error` shows the text under the right field.
- Always return the cleaned data.

### Edit an existing place

`travel/views.py`

```python
def place_update(request, pk):
    place = get_object_or_404(Place, pk=pk)
    form = PlaceForm(request.POST or None, instance=place)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Place updated.")
        return redirect("place_detail", pk=place.pk)
    return render(request, "travel/form.html", {"form": form, "heading": "Edit place"})
```

- `instance=place` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`travel/views.py`

```python
def place_delete(request, pk):
    place = get_object_or_404(Place, pk=pk)
    if request.method == "POST":
        place.delete()
        messages.success(request, "Place deleted.")
        return redirect("place_list")
    return render(request, "travel/confirm_delete.html", {"object": place})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- Closing before opening shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second place | Pass `instance=place` to the form. |
| `KeyError: 'opens'` | Use `data.get("opens")`. A wrong field is missing from the dictionary. |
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
