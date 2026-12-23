# Part 16: Search, filters and pagination

**Project:** Smart Lost-and-Found Matcher | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find an item quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Join filters for kind and category
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=keys&kind=found`.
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

Open http://127.0.0.1:8000/items/?q=bag in your browser.

## Build it yourself, step by step

1. Read `q`, `kind` and `category` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 items per page.
4. Create `_pagination.html`.
5. Add a status filter to the claims page.

## Files in this part

| File | Status |
|---|---|
| `lostfound/templates/lostfound/_pagination.html` | new |
| `lostfound/templates/lostfound/claim_list.html` | changed |
| `lostfound/templates/lostfound/item_list.html` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Search and filter

`lostfound/views.py`

```python
if query:
    items = items.filter(
        Q(title__icontains=query)
        | Q(description__icontains=query)
        | Q(place__name__icontains=query)
    )
if kind:
    items = items.filter(kind=kind)
if category:
    items = items.filter(category=category)
```

- `|` between `Q` objects means OR.
- `place__name` looks inside the linked Place table.
- Each filter makes the list smaller, so they work together.

### Six items on each page

`lostfound/views.py`

```python
"page": Paginator(items, 6).get_page(request.GET.get("page")),
"query": query, "kind": kind, "category": category,
"kinds": KINDS, "categories": CATEGORIES,
```

- `get_page` also handles wrong page numbers safely.
- The chosen values go back to the page, so the form remembers them.

### Page links

`lostfound/templates/lostfound/_pagination.html`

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

- Searching `gate` shows items found at the main gate
- Lost and Keys together show only lost keys
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `items`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does place__name__icontains do?

   <details><summary>Answer</summary>It searches in the name of the linked place.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
