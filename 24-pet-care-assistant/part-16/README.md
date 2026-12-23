# Part 16: Search, filters and pagination

**Project:** Pet Care Assistant | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find pets and past work quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Combine filters
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=dog&page=2`.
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

Open http://127.0.0.1:8000/pets/?species=dog in your browser.

## Build it yourself, step by step

1. Read `q`, `species` and `mine` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 pets per page.
4. Create `_pagination.html`.
5. Add a filter for the kind of work to the history page.

## Files in this part

| File | Status |
|---|---|
| `pets/templates/pets/_pagination.html` | new |
| `pets/templates/pets/history.html` | changed |
| `pets/templates/pets/pet_list.html` | changed |
| `pets/views.py` | changed |

## Code explained

### Search and filter pets

`pets/views.py`

```python
query = request.GET.get("q", "").strip()
species = request.GET.get("species", "")
if query:
    pets = pets.filter(
        Q(name__icontains=query) | Q(breed__icontains=query) | Q(notes__icontains=query)
    )
if species:
    pets = pets.filter(species=species)
if request.GET.get("mine") and request.user.is_authenticated:
    pets = pets.filter(owner=request.user)
page = Paginator(pets, 6).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- Each filter makes the list smaller.
- We start from `visible_to`, so private pets stay private.

### Filter the history

`pets/views.py`

```python
kind = request.GET.get("kind", "")
if kind:
    logs = logs.filter(kind=kind)
page = Paginator(logs, 10).get_page(request.GET.get("page"))
```

- An empty value means no filter.
- `get_page` also handles wrong page numbers safely.

### Page links

`pets/templates/pets/_pagination.html`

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

- The filter Dog shows Bruno and Simba
- Page numbers appear when there are more than 6 pets
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| Other users' pets appear in the search | Start with `visible_to(request.user)`, not `objects.all()`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
