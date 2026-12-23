# Part 16: Search, filters and pagination

**Project:** Smart Parking Slot Finder | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find parking areas and bookings quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter and sort a list
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=mall&page=2`.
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

Open http://127.0.0.1:8000/areas/?q=garden in your browser.

## Build it yourself, step by step

1. Read `q`, `vehicle` and `sort` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 areas per page.
4. Create `_pagination.html`.
5. Add Coming, Finished and Cancelled tabs to My bookings.

## Files in this part

| File | Status |
|---|---|
| `parking/static/parking/style.css` | changed |
| `parking/templates/parking/_pagination.html` | new |
| `parking/templates/parking/area_list.html` | changed |
| `parking/templates/parking/booking_list.html` | changed |
| `parking/views.py` | changed |

## Code explained

### Search, filter and sort

`parking/views.py`

```python
query = request.GET.get("q", "").strip()
vehicle = request.GET.get("vehicle", "")
if query:
    areas = areas.filter(Q(name__icontains=query) | Q(address__icontains=query))
if vehicle in Vehicle.values:
    areas = areas.filter(slots__vehicle=vehicle).distinct()
if request.GET.get("sort") == "price":
    areas = areas.order_by("price_per_hour", "name")
page = Paginator(areas, 6).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- `slots__vehicle` looks into the linked Slot table.
- `distinct` shows each area only once.

### Filter bookings by time

`parking/views.py`

```python
show = request.GET.get("show", "")
now = timezone.now()
if show == "coming":
    bookings = bookings.filter(cancelled=False, end__gt=now)
elif show == "finished":
    bookings = bookings.filter(cancelled=False, end__lte=now)
elif show == "cancelled":
    bookings = bookings.filter(cancelled=True)
page = Paginator(bookings, 10).get_page(request.GET.get("page"))
```

- The end time tells us if a booking is finished.
- `page=9999` is also safe with `get_page`.

### Page links

`parking/templates/parking/_pagination.html`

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

- Searching `garden` shows only Lake Garden Parking
- `/areas/` shows 6 areas and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| One area is shown many times | Add `.distinct()` after the slots filter. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
