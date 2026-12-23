# Part 08: Forms: report an item

**Project:** Smart Lost-and-Found Matcher | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add an item with a safe, checked form.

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

Open http://127.0.0.1:8000/items/add/ in your browser.

## Build it yourself, step by step

1. Create `lostfound/forms.py` with `ItemForm`.
2. Write the `item_create` view.
3. Add `items/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button for the form on the list page.

## Files in this part

| File | Status |
|---|---|
| `lostfound/forms.py` | new |
| `lostfound/templates/lostfound/_fields.html` | new |
| `lostfound/templates/lostfound/form.html` | new |
| `lostfound/templates/lostfound/item_list.html` | changed |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |

## Code explained

### The form class

`lostfound/forms.py`

```python
class ItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Item
        fields = ["kind", "title", "category", "colour", "place", "date", "description"]
        labels = {"kind": "Did you lose it or find it?"}
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 4}),
        }
```

- Only the listed `fields` appear.
- `DateInput` with `type: date` opens a date picker.
- Fields with `choices` become dropdowns automatically.

### Show, check, save

`lostfound/views.py`

```python
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Report an item"}
    return render(request, "lostfound/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`lostfound/templates/lostfound/form.html`

```html
<form method="post" enctype="multipart/form-data" class="card card-body">
  {% csrf_token %}
  {% include "lostfound/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows dropdowns, a date picker and a text box
- Saving opens the page of the new item
- An empty required field is not accepted

![Part 8 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `CSRF verification failed` | Add `{% csrf_token %}` inside the form tag. |
| Nothing is saved | Check that the form has `method="post"`. |
| The saved date is missing in the edit form | Date pickers need `format="%Y-%m-%d"`. |

## Quick quiz

1. Which method is used to send form data for saving?

   <details><summary>Answer</summary>POST</details>

2. What does is_valid() do?

   <details><summary>Answer</summary>It checks all fields and collects the errors.</details>

3. Why redirect after saving?

   <details><summary>Answer</summary>So a page refresh does not send the form again.</details>

---

Next: [Part 09](../part-09/README.md)
