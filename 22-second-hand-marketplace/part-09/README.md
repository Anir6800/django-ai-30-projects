# Part 09: Edit, delete and validation

**Project:** Second-Hand Product Marketplace | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that the price makes sense.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `product updated` shown on the next page.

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

Open http://127.0.0.1:8000/products/ in your browser.

## Build it yourself, step by step

1. Add `clean_price` to `ProductForm`.
2. Write the `product_update` and `product_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `market/forms.py` | changed |
| `market/templates/market/base.html` | changed |
| `market/templates/market/confirm_delete.html` | new |
| `market/templates/market/product_detail.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### Your own rule

`market/forms.py`

```python
def clean_price(self):
    price = self.cleaned_data["price"]
    original_price = self.cleaned_data.get("original_price")
    if original_price and price > original_price:
        raise forms.ValidationError("A used item cannot cost more than a new one.")
    return price
```

- The name must be `clean_` plus the field name.
- `original_price` comes earlier in the field list, so it is already checked.
- Always return the cleaned value.

### Edit an existing product

`market/views.py`

```python
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_detail", pk=product.pk)
    context = {"form": form, "heading": "Edit product"}
```

- `instance=product` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`market/views.py`

```python
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "market/confirm_delete.html", {"object": product})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A price above the new price shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second product | Pass `instance=product` to the form. |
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
