# Part 16: Search, filters and pagination

**Project:** AI Grammar and Tone Rewriter | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find drafts and results quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by tone
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=notice&page=2`.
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

Open http://127.0.0.1:8000/drafts/?q=notice in your browser.

## Build it yourself, step by step

1. Read `q` from `request.GET` in `draft_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 4 drafts per page.
4. Create `_pagination.html`.
5. Add a filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `writer/templates/writer/_pagination.html` | new |
| `writer/templates/writer/draft_list.html` | changed |
| `writer/templates/writer/rewrite_list.html` | changed |
| `writer/views.py` | changed |

## Code explained

### Search and paginate

`writer/views.py`

```python
def draft_list(request):
    drafts = Draft.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        drafts = drafts.filter(
            Q(title__icontains=query) | Q(text__icontains=query)
        )
    page = Paginator(drafts, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "writer/draft_list.html", context)
```

- `|` between `Q` objects means OR.
- `get_page` also handles wrong page numbers safely.

### Filter by tone

`writer/views.py`

```python
tone = request.GET.get("tone", "")
if tone in dict(TONES):
    rewrites = rewrites.filter(tone=tone)
page = Paginator(rewrites, 10).get_page(request.GET.get("page"))
context = {"page": page, "tone": tone}
return render(request, "writer/rewrite_list.html", context)
```

- `dict(TONES)` makes sure that only a known tone is used.
- An empty value shows all results.

### Page links

`writer/templates/writer/_pagination.html`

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

- Searching `notice` shows only matching drafts
- `/drafts/` shows 4 drafts and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `drafts`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
