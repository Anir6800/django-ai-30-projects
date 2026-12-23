# Part 16: Search, filters and pagination

**Project:** Blood Donor Finder | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find donors and requests quickly, even when there are hundreds.

After this part you can:

- Search in a linked table
- Filter by blood group and answer
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=naroda&page=2`.
- **Double underscore:** `area__name` means: go to the area and look at its name.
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

Open http://127.0.0.1:8000/donors/?q=naroda in your browser.

## Build it yourself, step by step

1. Read `q` and `group` from `request.GET` in `donor_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 9 donors per page.
4. Create `_pagination.html`.
5. Add an answer filter to the Requests page.

## Files in this part

| File | Status |
|---|---|
| `donors/templates/donors/_pagination.html` | new |
| `donors/templates/donors/donor_list.html` | changed |
| `donors/templates/donors/request_list.html` | changed |
| `donors/views.py` | changed |

## Code explained

### Search and filter

`donors/views.py`

```python
query = request.GET.get("q", "").strip()
group = request.GET.get("group", "")
if query:
    donors = donors.filter(
        Q(area__name__icontains=query) | Q(area__city__icontains=query)
    )
if group:
    donors = donors.filter(blood_group=group)
page = Paginator(donors, 9).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- `icontains` ignores capital letters.
- The search and the group filter work together.

### Filter requests by answer

`donors/views.py`

```python
status = request.GET.get("status", "")
if status:
    sent = sent.filter(status=status)
sent = sent.select_related("need", "donor")
page = Paginator(sent, 10).get_page(request.GET.get("page"))
```

- An empty value means no filter.
- We show 10 requests on each page.

### Page links

`donors/templates/donors/_pagination.html`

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

- Searching `naroda` shows only donors from Naroda
- `/donors/` shows 9 donors and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Choosing O+ finds nothing | In an address, `+` means a space. A form writes it correctly as `%2B`. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `donors`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does area__city mean in a filter?

   <details><summary>Answer</summary>The city of the linked area.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
