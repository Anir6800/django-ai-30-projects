# Part 16: Search, filters and pagination

**Project:** AI Language Pronunciation Assistant | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find phrases by word, language and level, and find the results they should repeat.

After this part you can:

- Search in two fields
- Filter by language, level and score
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=python&page=2`.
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

Open http://127.0.0.1:8000/phrases/?q=how in your browser.

## Build it yourself, step by step

1. Read `q`, `language` and `level` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 phrases per page.
4. Create `_pagination.html`.
5. Add a score filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `speaking/templates/speaking/_pagination.html` | new |
| `speaking/templates/speaking/attempt_list.html` | changed |
| `speaking/templates/speaking/phrase_list.html` | changed |
| `speaking/views.py` | changed |

## Code explained

### Search and filter

`speaking/views.py`

```python
query = request.GET.get("q", "").strip()
language, level = request.GET.get("language", ""), request.GET.get("level", "")
if query:
    phrases = phrases.filter(Q(text__icontains=query) | Q(meaning__icontains=query))
if language.isdecimal():
    phrases = phrases.filter(language=language)
if level:
    phrases = phrases.filter(level=level)
```

- `|` between `Q` objects means OR.
- `isdecimal` ignores a wrong language number in the address.
- Filters can be combined, because each one narrows the list.

### Filter by score

`speaking/views.py`

```python
result = request.GET.get("result", "")
if result == "practise":
    attempts = attempts.filter(score__lt=80)
elif result == "good":
    attempts = attempts.filter(score__gte=80)
```

- `__lt` means less than.
- `__gte` means greater than or equal to.

### Page links

`speaking/templates/speaking/_pagination.html`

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

- Searching `water` finds the Hindi phrase by its meaning
- `/phrases/` shows 6 phrases and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `phrases`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
