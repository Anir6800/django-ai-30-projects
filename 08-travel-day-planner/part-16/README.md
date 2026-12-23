# Part 16: Search, filters and pagination

**Project:** AI Travel Day Planner | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find places and old plans quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by interest and city
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=fort&page=2`.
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

Open http://127.0.0.1:8000/places/?q=jaipur in your browser.

## Build it yourself, step by step

1. Read `q` and `interest` from `request.GET` in `place_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 9 places per page.
4. Create `_pagination.html`.
5. Add a city filter to the My plans page.

## Files in this part

| File | Status |
|---|---|
| `travel/templates/travel/_pagination.html` | new |
| `travel/templates/travel/place_list.html` | changed |
| `travel/templates/travel/plan_list.html` | changed |
| `travel/views.py` | changed |

## Code explained

### Search, filter and paginate

`travel/views.py`

```python
def place_list(request):
    places = Place.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    interest = request.GET.get("interest", "")
    if query:
        places = places.filter(
            Q(name__icontains=query)
            | Q(city__icontains=query)
            | Q(about__icontains=query)
        )
    if interest:
        places = places.filter(interest=interest)
    page = Paginator(places, 9).get_page(request.GET.get("page"))
    return render(request, "travel/place_list.html", {
        "page": page, "query": query, "interest": interest, "interests": Interest.choices,
    })
```

- `|` between `Q` objects means OR.
- The two filters work together.
- `get_page` also handles wrong page numbers safely.

### Filter plans by city

`travel/views.py`

```python
city = request.GET.get("city", "")
cities = sorted(set(plans.values_list("trip__city", flat=True)))
if city:
    plans = plans.filter(trip__city=city)
page = Paginator(plans, 10).get_page(request.GET.get("page"))
```

- The list of cities comes from the user's own plans.
- An empty value means no filter.

### Page links

`travel/templates/travel/_pagination.html`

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

- Searching `jaipur` shows its 8 places
- `/places/` shows 9 places and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `places`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
