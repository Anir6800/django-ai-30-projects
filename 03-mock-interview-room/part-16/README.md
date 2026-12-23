# Part 16: Search, filters and pagination

**Project:** AI Mock Interview Room | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find the right questions quickly by word, role and level.

After this part you can:

- Search in two fields
- Filter by role and level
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

Open http://127.0.0.1:8000/questions/?q=python in your browser.

## Build it yourself, step by step

1. Read `q`, `role` and `level` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 questions per page.
4. Create `_pagination.html`.
5. Add the search form to the list page.

## Files in this part

| File | Status |
|---|---|
| `interview/templates/interview/_pagination.html` | new |
| `interview/templates/interview/interview_list.html` | changed |
| `interview/templates/interview/question_list.html` | changed |
| `interview/views.py` | changed |

## Code explained

### Search and filter

`interview/views.py`

```python
query = request.GET.get("q", "").strip()
role, level = request.GET.get("role", ""), request.GET.get("level", "")
if query:
    questions = questions.filter(
        Q(text__icontains=query) | Q(key_points__icontains=query)
    )
if role.isdecimal():
    questions = questions.filter(role=role)
if level:
    questions = questions.filter(level=level)
```

- `|` between `Q` objects means OR.
- `isdecimal` ignores a wrong role number in the address.
- Filters can be combined, because each one narrows the list.

### Send one page to the template

`interview/views.py`

```python
"page": Paginator(questions, 6).get_page(request.GET.get("page")),
"query": query, "role": role, "level": level,
"roles": Role.objects.all(), "levels": Question.LEVELS,
```

- 6 questions are shown on each page.
- `get_page` also handles wrong page numbers safely.

### Page links

`interview/templates/interview/_pagination.html`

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

- Searching `django` shows only matching questions
- `/questions/` shows 6 questions and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `questions`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
