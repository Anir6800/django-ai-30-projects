# Part 07: List and detail pages

**Project:** Second-Hand Product Marketplace | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read products from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

1. Write `product_list` and `product_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Add `django.contrib.humanize` to `INSTALLED_APPS`.
4. Create the list and detail templates.
5. Add a Products link to the menu.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `market/templates/market/base.html` | changed |
| `market/templates/market/home.html` | changed |
| `market/templates/market/product_detail.html` | new |
| `market/templates/market/product_list.html` | new |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### Two database views

`market/views.py`

```python
def product_list(request):
    products = Product.objects.select_related("category")
    return render(request, "market/product_list.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "market/product_detail.html", {"product": product})
```

- `select_related` reads each product and its category in one query.
- `get_object_or_404` finds one product or shows a 404.

### A URL with a number

`market/urls.py`

```python
path("products/", views.product_list, name="product_list"),
path("products/<int:pk>/", views.product_detail, name="product_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Easy to read numbers

`market/templates/market/product_detail.html`

```html
<p class="fs-3 fw-semibold mb-1">Rs {{ product.price|intcomma }}</p>
<p class="text-secondary">
  Price when new: Rs {{ product.original_price|intcomma }} |
  {% if product.age_years %}
  {{ product.age_years }} year{{ product.age_years|pluralize }} old
  {% else %}Less than 1 year old{% endif %} |
  {{ product.area }}
</p>
```

- `intcomma` writes 12000 as 12,000.
- It needs `django.contrib.humanize` in `INSTALLED_APPS`.
- `pluralize` adds the s in years.

## Expected output

- `/products/` shows 20 product cards
- Prices have a comma, such as Rs 7,500
- `/products/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `'humanize' is not a registered tag library` | Add `django.contrib.humanize` to `INSTALLED_APPS`. |
| `NoReverseMatch` | Pass the number: `{% url 'product_detail' product.pk %}`. |

## Quick quiz

1. What does select_related do?

   <details><summary>Answer</summary>It reads the linked category in the same query, so the page is faster.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. Why do we not show the contact now?

   <details><summary>Answer</summary>Anyone on the internet could collect phone numbers.</details>

---

Next: [Part 08](../part-08/README.md)
