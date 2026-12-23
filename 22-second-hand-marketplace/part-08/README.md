# Part 08: Forms: add a product

**Project:** Second-Hand Product Marketplace | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add a product with a safe, checked form.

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

Open http://127.0.0.1:8000/products/add/ in your browser.

## Build it yourself, step by step

1. Create `market/forms.py` with `ProductForm`.
2. Write the `product_create` view.
3. Add `products/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button for the form on the list page.

## Files in this part

| File | Status |
|---|---|
| `market/forms.py` | new |
| `market/templates/market/_fields.html` | new |
| `market/templates/market/form.html` | new |
| `market/templates/market/product_list.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### The form class

`market/forms.py`

```python
class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["title", "category", "condition", "age_years", "original_price",
                  "price", "area", "description", "contact"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
```

- Only the listed `fields` appear.
- `category` becomes a dropdown because it is a ForeignKey.
- The validators of the model also work in the form.

### Show, check, save

`market/views.py`

```python
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        return redirect("product_detail", pk=product.pk)
    context = {"form": form, "heading": "Add a product"}
    return render(request, "market/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`market/templates/market/form.html`

```html
<form method="post" enctype="multipart/form-data" class="card card-body">
  {% csrf_token %}
  {% include "market/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form asks for the title, category, condition, age, two prices, area, description and contact
- Saving opens the page of the new product
- An empty required field is not accepted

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
