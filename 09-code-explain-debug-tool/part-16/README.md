# Part 16: Search, filters and pagination

**Project:** Code Explanation and Debug Tool | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find snippets and results quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by health score
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=bill&page=2`.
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

Open http://127.0.0.1:8000/snippets/?q=bill in your browser.

## Build it yourself, step by step

1. Read `q` from `request.GET` in `snippet_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 4 snippets per page.
4. Create `_pagination.html`.
5. Add a filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `codehelper/templates/codehelper/_pagination.html` | new |
| `codehelper/templates/codehelper/report_list.html` | changed |
| `codehelper/templates/codehelper/snippet_list.html` | changed |
| `codehelper/views.py` | changed |

## Code explained

### Search and paginate

`codehelper/views.py`

```python
def snippet_list(request):
    snippets = Snippet.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        snippets = snippets.filter(
            Q(title__icontains=query)
            | Q(goal__icontains=query)
            | Q(code__icontains=query)
        )
    page = Paginator(snippets, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "codehelper/snippet_list.html", context)
```

- `|` between `Q` objects means OR.
- `get_page` also handles wrong page numbers safely.

### Filter by health score

`codehelper/views.py`

```python
level = request.GET.get("level", "")
if level == "low":
    reports = reports.filter(score__lt=60)
elif level == "medium":
    reports = reports.filter(score__gte=60, score__lt=100)
elif level == "high":
    reports = reports.filter(score=100)
```

- `__lt` means less than.
- `__gte` means greater than or equal to.

### Page links

`codehelper/templates/codehelper/_pagination.html`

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

- Searching `bill` shows only matching snippets
- `/snippets/` shows 4 snippets and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `snippets`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
