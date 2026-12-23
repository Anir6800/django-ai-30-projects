# Part 08: Forms: add a parking area

**Project:** Smart Parking Slot Finder | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let people add a parking area with a safe, checked form.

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

Open http://127.0.0.1:8000/areas/add/ in your browser.

## Build it yourself, step by step

1. Create `parking/forms.py` with `AreaForm`.
2. Write the `area_create` view.
3. Add `areas/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the list page.

## Files in this part

| File | Status |
|---|---|
| `parking/forms.py` | new |
| `parking/templates/parking/_fields.html` | new |
| `parking/templates/parking/area_list.html` | changed |
| `parking/templates/parking/form.html` | new |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### The form class

`parking/forms.py`

```python
class AreaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ParkingArea
        fields = ["name", "address", "lat", "lng", "price_per_hour",
                  "car_slots", "bike_slots"]
```

- Only the listed `fields` appear.
- Django chooses number boxes for number fields.

### Show, check, save

`parking/views.py`

```python
def area_create(request):
    form = AreaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        area = form.save()
        area.make_slots()
        return redirect("area_detail", pk=area.pk)
    context = {"form": form, "heading": "Add a parking area"}
    return render(request, "parking/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- After saving, `make_slots` adds the slots.

### The form in HTML

`parking/templates/parking/form.html`

```html
<form method="post" class="card card-body">
  {% csrf_token %}
  {% include "parking/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows seven fields
- Saving opens the new area with all its slots
- An empty name is not accepted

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
