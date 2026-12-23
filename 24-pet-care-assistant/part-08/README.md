# Part 08: Forms: add a pet

**Project:** Pet Care Assistant | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let people add a pet with a safe, checked form.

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

Open http://127.0.0.1:8000/pets/add/ in your browser.

## Build it yourself, step by step

1. Create `pets/forms.py` with `PetForm`.
2. Write the `pet_create` view.
3. Add `pets/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the list page.

## Files in this part

| File | Status |
|---|---|
| `pets/forms.py` | new |
| `pets/templates/pets/_fields.html` | new |
| `pets/templates/pets/form.html` | new |
| `pets/templates/pets/pet_list.html` | changed |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### The form class

`pets/forms.py`

```python
class PetForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Pet
        fields = ["name", "species", "breed", "birth_date", "weight", "notes"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
```

- Only the listed `fields` appear.
- `type: date` shows a calendar in the browser.
- `rows` sets the height of the text box.

### Show, check, save

`pets/views.py`

```python
def pet_create(request):
    form = PetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        pet = form.save()
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Add a pet"}
    return render(request, "pets/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`pets/templates/pets/form.html`

```html
<form method="post" class="card card-body">
  {% csrf_token %}
  {% include "pets/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows six fields and a calendar
- Saving opens the new pet's page
- A pet without a name is not accepted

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
