# Part 16: Search, filters and pagination

**Project:** Personal Expense Insight Tool | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find expenses and results quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter inside JSON data
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=bus&page=2`.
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

Open http://127.0.0.1:8000/expenses/?q=bus in your browser.

## Build it yourself, step by step

1. Read `q` from `request.GET` in `expense_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 10 expenses per page.
4. Create `_pagination.html`.
5. Add a budget filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `expenses/templates/expenses/_pagination.html` | new |
| `expenses/templates/expenses/expense_list.html` | changed |
| `expenses/templates/expenses/report_list.html` | changed |
| `expenses/views.py` | changed |

## Code explained

### Search and paginate

`expenses/views.py`

```python
def expense_list(request):
    expenses = Expense.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        expenses = expenses.filter(
            Q(note__icontains=query) | Q(category__icontains=query)
        )
    page = Paginator(expenses, 10).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "expenses/expense_list.html", context)
```

- `|` between `Q` objects means OR.
- `get_page` also handles wrong page numbers safely.

### Filter inside JSON data

`expenses/views.py`

```python
budget = request.GET.get("budget", "")
if budget in ("over", "ok"):
    reports = reports.filter(data__over_budget=(budget == "over"))
page = Paginator(reports, 10).get_page(request.GET.get("page"))
context = {"page": page, "budget": budget}
return render(request, "expenses/report_list.html", context)
```

- `data__over_budget` looks inside the saved JSON.
- Any other value in the address is ignored.

### Page links

`expenses/templates/expenses/_pagination.html`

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

- Searching `bus` shows only the bus passes
- After the sample import, `/expenses/` has 4 pages
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `expenses`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
