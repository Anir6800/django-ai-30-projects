# Part 16: Search, filters and pagination

**Project:** Plant Disease Identifier | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a disease or an old result quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by the main sign
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=tomato&sign=brown`.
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

Open http://127.0.0.1:8000/diseases/?q=tomato in your browser.

## Build it yourself, step by step

1. Read `q` and `sign` from `request.GET` in `disease_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 diseases per page.
4. Create `_pagination.html`.
5. Add a result filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `plantcare/templates/plantcare/_pagination.html` | new |
| `plantcare/templates/plantcare/checkup_list.html` | changed |
| `plantcare/templates/plantcare/disease_list.html` | changed |
| `plantcare/views.py` | changed |

## Code explained

### Search and filter

`plantcare/views.py`

```python
if query:
    diseases = diseases.filter(
        Q(name__icontains=query)
        | Q(crop__name__icontains=query)
        | Q(crop__local_name__icontains=query)
    )
if sign:
    diseases = diseases.filter(main_sign=sign)
page = Paginator(diseases, 6).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- `crop__local_name` finds a tomato disease with the word tamatar.
- Both filters work together.

### Six diseases on each page

`plantcare/views.py`

```python
page = Paginator(diseases, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "sign": sign, "signs": SIGNS}
return render(request, "plantcare/disease_list.html", context)
```

- `get_page` also handles wrong page numbers safely.
- The chosen values go back to the page, so the form remembers them.

### Page links

`plantcare/templates/plantcare/_pagination.html`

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

- Searching `tamatar` shows the three tomato diseases
- `/diseases/` shows 6 cards and 3 page numbers
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `diseases`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does crop__name__icontains do?

   <details><summary>Answer</summary>It searches in the name of the linked crop.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
