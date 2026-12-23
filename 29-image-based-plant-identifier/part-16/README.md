# Part 16: Search, filters and pagination

**Project:** Image-Based Plant Identifier | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a plant or an old result quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by the leaf shape
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=tulsi&shape=oval`.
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

Open http://127.0.0.1:8000/plants/?q=tree in your browser.

## Build it yourself, step by step

1. Read `q` and `shape` from `request.GET` in `plant_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 plants per page.
4. Create `_pagination.html`.
5. Add a confidence filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `plantid/templates/plantid/_pagination.html` | new |
| `plantid/templates/plantid/plant_list.html` | changed |
| `plantid/templates/plantid/result_list.html` | changed |
| `plantid/views.py` | changed |

## Code explained

### Search and filter

`plantid/views.py`

```python
if query:
    plants = plants.filter(
        Q(name__icontains=query)
        | Q(local_name__icontains=query)
        | Q(plant_type__name__icontains=query)
    )
if shape:
    plants = plants.filter(leaf_shape=shape)
```

- `|` between `Q` objects means OR.
- `local_name` finds Hibiscus with the word gudhal.
- Both filters work together.

### Six plants on each page

`plantid/views.py`

```python
page = Paginator(plants, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "shape": shape, "shapes": SHAPES}
return render(request, "plantid/plant_list.html", context)
```

- `get_page` also handles wrong page numbers safely.
- The chosen values go back to the page, so the form remembers them.

### Page links

`plantid/templates/plantid/_pagination.html`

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

- Searching `gudhal` shows Hibiscus
- `/plants/` shows 6 cards and 3 page numbers
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `plants`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does plant_type__name__icontains do?

   <details><summary>Answer</summary>It searches in the name of the linked plant type.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
