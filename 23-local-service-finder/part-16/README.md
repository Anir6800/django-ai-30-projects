# Part 16: Search, filters and pagination

**Project:** Local Service Finder | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find providers and bookings quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter and sort a list
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=laptop&page=2`.
- **icontains:** Finds text anywhere and ignores capital letters.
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

Open http://127.0.0.1:8000/providers/?q=laptop in your browser.

## Build it yourself, step by step

1. Read `q`, `category` and `sort` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 9 providers per page.
4. Create `_pagination.html`.
5. Add a status filter to the bookings page.

## Files in this part

| File | Status |
|---|---|
| `services_app/templates/services_app/_pagination.html` | new |
| `services_app/templates/services_app/booking_list.html` | changed |
| `services_app/templates/services_app/provider_list.html` | changed |
| `services_app/views.py` | changed |

## Code explained

### Search, filter and sort

`services_app/views.py`

```python
query = request.GET.get("q", "").strip()
category = request.GET.get("category", "")
if query:
    providers = providers.filter(
        Q(name__icontains=query)
        | Q(about__icontains=query)
        | Q(area__name__icontains=query)
    )
if category:
    providers = providers.filter(category=category)
if request.GET.get("sort") == "price":
    providers = providers.order_by("rate")
```

- `|` between `Q` objects means OR.
- `area__name` looks into the linked Area table.
- `order_by("rate")` puts the lowest price first.

### Filter bookings by status

`services_app/views.py`

```python
status = request.GET.get("status", "")
if status:
    bookings = bookings.filter(status=status)
page = Paginator(bookings, 10).get_page(request.GET.get("page"))
```

- An empty value means no filter.
- `get_page` also handles wrong page numbers safely.

### Page links

`services_app/templates/services_app/_pagination.html`

```html
{% for number in page.paginator.page_range %}
<li class="page-item {% if number == page.number %}active{% endif %}">
  <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
</li>
{% endfor %}
```

- `{% querystring %}` changes only the page number.
- The search word stays in the address.

## Expected output

- Searching `laptop` shows only two providers
- `/providers/` shows 9 providers and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `providers`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
