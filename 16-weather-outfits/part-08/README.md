# Part 08: Forms: add an item

**Project:** Weather-Based Outfit Recommender | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add an item with a safe, checked form.

After this part you can:

- Create a ModelForm
- Handle GET and POST in one view
- Protect a form with a CSRF token

## The idea in simple words

At a laundry you fill a small slip: shirt, blue, cotton. The worker checks the slip and then takes the shirt. Our form is that slip.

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

1. Create `outfits/forms.py` with `ItemForm`.
2. Show the occasions as checkboxes and join them in `clean_occasions`.
3. Write the `item_create` view.
4. Add `items/add/` to `urls.py`.
5. Create `form.html` and `_fields.html`.
6. Add an Add item button on the list page.

## Files in this part

| File | Status |
|---|---|
| `outfits/forms.py` | new |
| `outfits/static/outfits/style.css` | changed |
| `outfits/templates/outfits/_fields.html` | new |
| `outfits/templates/outfits/form.html` | new |
| `outfits/templates/outfits/item_list.html` | changed |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### The form class

`outfits/forms.py`

```python
class ItemForm(BootstrapMixin, forms.ModelForm):
    occasions = forms.MultipleChoiceField(
        choices=OCCASIONS, widget=forms.CheckboxSelectMultiple, label="Good for",
    )

    class Meta:
        model = ClothingItem
        fields = ["name", "kind", "colour", "warmth", "rain_safe", "occasions"]
```

- Only the listed `fields` appear.
- `occasions` is changed from a text box to checkboxes.

### Many boxes become one text

`outfits/forms.py`

```python
def clean_occasions(self):
    return ", ".join(self.cleaned_data["occasions"])
```

- The ticked boxes arrive as a list.
- We save them as `college, home` in one column.

### Show, check, save

`outfits/views.py`

```python
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Add an item"}
    return render(request, "outfits/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

## Expected output

- The form shows six fields, with checkboxes for occasions
- Saving opens the new item's page
- An item without a name or occasion is not accepted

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
