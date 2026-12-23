# Part 09: Edit, delete and validation

**Project:** Smart Parking Slot Finder | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check the price and the number of slots.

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

Open http://127.0.0.1:8000/areas/ in your browser.

## Build it yourself, step by step

1. Add `clean_price_per_hour` and `clean` to `AreaForm`.
2. Write the `area_update` and `area_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `parking/forms.py` | changed |
| `parking/templates/parking/area_detail.html` | changed |
| `parking/templates/parking/base.html` | changed |
| `parking/templates/parking/confirm_delete.html` | new |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### A rule for two fields

`parking/forms.py`

```python
def clean(self):
    data = super().clean()
    cars, bikes = data.get("car_slots"), data.get("bike_slots")
    if cars is None or bikes is None:
        return data
    if not 1 <= cars + bikes <= 200:
        raise forms.ValidationError("An area needs 1 to 200 slots.")
    if cars < self.old_cars or bikes < self.old_bikes:
        raise forms.ValidationError("You can add slots, but you cannot remove them.")
    return data
```

- `clean` can compare several fields.
- `data.get` is safe when one field has an error.
- Slots can be added but not removed.

### Edit an existing area

`parking/views.py`

```python
def area_update(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    form = AreaForm(request.POST or None, instance=area)
    if request.method == "POST" and form.is_valid():
        form.save()
        area.make_slots()
        messages.success(request, "Parking area updated.")
        return redirect("area_detail", pk=area.pk)
    context = {"form": form, "heading": "Edit parking area"}
    return render(request, "parking/form.html", context)
```

- `instance=area` fills the form with old data.
- `make_slots` adds only the new slots.

### Delete safely

`parking/views.py`

```python
def area_delete(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    if request.method == "POST":
        area.delete()
        messages.success(request, "Parking area deleted.")
        return redirect("area_list")
    return render(request, "parking/confirm_delete.html", {"object": area})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A smaller number of slots shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second area | Pass `instance=area` to the form. |
| `'>' not supported between 'NoneType' and 'int'` | A field had an error. Check for `None` before you compare. |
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
