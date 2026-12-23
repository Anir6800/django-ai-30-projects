# Part 16: Search, filters and pagination

**Project:** Mental Wellness Journal | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Find old entries by word, mood and date, and show five entries on each page.

After this part you can:

- Use a form for GET filters
- Filter by a date range
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=music&page=2`.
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

Open http://127.0.0.1:8000/entries/?q=friends in your browser.

## Build it yourself, step by step

1. Create `FilterForm` with word, mood, from and to.
2. Write the `apply` method.
3. Use `Paginator` with 5 entries per page.
4. Create `_pagination.html`.
5. Show the form above the journal.

## Files in this part

| File | Status |
|---|---|
| `journal/forms.py` | changed |
| `journal/templates/journal/_pagination.html` | new |
| `journal/templates/journal/entry_list.html` | changed |
| `journal/views.py` | changed |

## Code explained

### One step for each filter

`journal/forms.py`

```python
def apply(self, entries):
    data = self.cleaned_data if self.is_valid() else {}
    if data.get("q"):
        entries = entries.filter(text__icontains=data["q"])
    if data.get("mood"):
        entries = entries.filter(mood=data["mood"])
    if data.get("start"):
        entries = entries.filter(date__gte=data["start"])
    if data.get("end"):
```

- `is_valid()` also checks the dates.
- Empty fields change nothing.

### A short view

`journal/views.py`

```python
form = FilterForm(request.GET)
entries = form.apply(Entry.objects.visible_to(request.user))
page = Paginator(entries, 5).get_page(request.GET.get("page"))
return render(request, "journal/entry_list.html", {"page": page, "form": form})
```

- Filter first, then cut into pages.
- Only the user's own entries are searched.

### Page links

`journal/templates/journal/_pagination.html`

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

- Searching `friends` shows only entries with this word
- Page numbers appear when there are more than 5 entries
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| A wrong date shows an error page | Check dates with a form, not with your own text code. |
| The list is empty after the change | Loop over `page`, not `entries`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data.</details>

2. What does date__gte mean?

   <details><summary>Answer</summary>The date is the same or later than the given day.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
