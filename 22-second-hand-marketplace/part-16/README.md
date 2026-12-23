# Part 16: Search, filters and pagination

**Project:** Second-Hand Product Marketplace | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help buyers find the right product by word, category, condition and price.

After this part you can:

- Search in several fields
- Use many filters together
- Split a long list into pages

## The idea in simple words

In a big shop you first go to the right floor, then to the right shelf, and then you look at the price tags. Each filter is one step like this.

- **Query string:** The part of an address after `?`, such as `?q=chair&max_price=2000`.
- **Lookups:** `price__lte` means lower than or equal, and `icontains` finds text anywhere.
- **Paginator:** Django's tool that cuts a long list into pages.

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

Open http://127.0.0.1:8000/products/?q=bicycle in your browser.

## Build it yourself, step by step

1. Read the five values from `request.GET` in `product_list`.
2. Filter one step after the other.
3. Hide sold products.
4. Use `Paginator` with 9 products per page.
5. Create `_filters.html` and `_pagination.html`.
6. Add a status filter to the offers page.

## Files in this part

| File | Status |
|---|---|
| `market/templates/market/_filters.html` | new |
| `market/templates/market/_pagination.html` | new |
| `market/templates/market/offer_list.html` | changed |
| `market/templates/market/product_list.html` | changed |
| `market/views.py` | changed |

## Code explained

### Each filter makes the list smaller

`market/views.py`

```python
if query:
    products = products.filter(
        Q(title__icontains=query)
        | Q(description__icontains=query)
        | Q(area__icontains=query)
    )
if category.isdecimal():
    products = products.filter(category_id=category)
if condition:
    products = products.filter(condition=condition)
if max_price.isdecimal():
    products = products.filter(price__lte=max_price)
if sort == "price":
    products = products.order_by("price", "id")
```

- `|` between `Q` objects means OR.
- `isdecimal()` ignores wrong values such as `abc`.
- An empty filter changes nothing.

### Order and pages

`market/views.py`

```python
if sort == "price":
    products = products.order_by("price", "id")
context = {
    "page": Paginator(products, 9).get_page(request.GET.get("page")),
```

- `order_by("price")` puts the cheapest product first.
- `get_page` also handles wrong page numbers safely.

### Page links

`market/templates/market/_pagination.html`

```html
{% for number in page.paginator.page_range %}
<li class="page-item {% if number == page.number %}active{% endif %}">
  <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
</li>
{% endfor %}
```

- `{% querystring %}` changes only the page number.
- The search word and filters stay in the address.

## Expected output

- Searching `dadar` shows the products in that area
- Phones up to Rs 6000 shows two products
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Field 'id' expected a number but got 'abc'` | Check the value with `isdecimal()` first. |
| The list is empty after the change | Loop over `page`, not `products`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does price__lte=2000 mean?

   <details><summary>Answer</summary>The price is 2000 or lower.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
