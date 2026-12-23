# Part 11: Sellers and permissions

**Project:** Second-Hand Product Marketplace | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every product to its seller, so everyone can see it but only the seller can change it.

After this part you can:

- Add an owner to a model
- Show a user only their own rows
- Stop users from editing other people's data

## The idea in simple words

In a street market everyone can look at every stall. But only the person behind the stall can change the price tag.

- **Owner:** The user who created the row. We save it with a ForeignKey.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Public and private:** The product is public. The Edit and Delete pages and the contact are not.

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

Open http://127.0.0.1:8000/products/mine/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Product`, then migrate.
2. Set the owner in `product_create`.
3. Use `owner=request.user` in edit and delete.
4. Write the `my_products` view.
5. Show the seller with `_seller.html`.
6. Add My products to the menu.

## Files in this part

| File | Status |
|---|---|
| `market/admin.py` | changed |
| `market/migrations/0002_product_owner.py` | new |
| `market/models.py` | changed |
| `market/templates/market/_seller.html` | new |
| `market/templates/market/base.html` | changed |
| `market/templates/market/product_detail.html` | changed |
| `market/templates/market/product_list.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### The seller of a product

`market/models.py`

```python
owner = models.ForeignKey(
    settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    null=True, blank=True, related_name="products",
    help_text="Empty means a sample product",
)
```

- `CASCADE` removes the products when the user account is deleted.
- Sample products have no owner, so `null=True`.

### Save the owner

`market/views.py`

```python
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.owner = request.user
        product.save()
        messages.success(request, "Product added.")
        return redirect("product_detail", pk=product.pk)
    context = {"form": form, "heading": "Add a product"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`market/views.py`

```python
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    form = ProductForm(request.POST or None, instance=product)
```

- The search includes `owner=request.user`.
- Other users get a 404 for the edit page.

## Expected output

- Your own product has a My product badge and Edit/Delete buttons
- Other users see your username but no Edit button
- The page `/products/mine/` shows only your products

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample products have no owner. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| `no such column: owner_id` | Run `makemigrations` and `migrate`. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Is hiding the Edit button enough?

   <details><summary>Answer</summary>No. The view must also check the owner.</details>

---

Next: [Part 12](../part-12/README.md)
