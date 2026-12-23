# Part 16: Search, filters and pagination

**Project:** AI Email Reply Generator | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find email templates and results quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by kind of email
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=meeting&page=2`.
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

Open http://127.0.0.1:8000/templates/?q=meeting in your browser.

## Build it yourself, step by step

1. Read `q` from `request.GET` in `email_template_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 4 email templates per page.
4. Create `_pagination.html`.
5. Add a filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/templates/mailhelper/_pagination.html` | new |
| `mailhelper/templates/mailhelper/email_template_list.html` | changed |
| `mailhelper/templates/mailhelper/reply_list.html` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### Search and paginate

`mailhelper/views.py`

```python
def email_template_list(request):
    templates = EmailTemplate.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        templates = templates.filter(
            Q(name__icontains=query) | Q(body__icontains=query)
        )
    page = Paginator(templates, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "mailhelper/email_template_list.html", context)
```

- `|` between `Q` objects means OR.
- `get_page` also handles wrong page numbers safely.

### Filter by kind of email

`mailhelper/views.py`

```python
intent = request.GET.get("intent", "")
if intent in dict(INTENTS):
    replies = replies.filter(intent=intent)
page = Paginator(replies, 10).get_page(request.GET.get("page"))
context = {"page": page, "intent": intent}
return render(request, "mailhelper/reply_list.html", context)
```

- `dict(INTENTS)` makes sure that only a known kind is used.
- An empty value shows all results.

### Page links

`mailhelper/templates/mailhelper/_pagination.html`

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

- Searching `meeting` shows only matching email templates
- `/templates/` shows 4 email templates and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `templates`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
