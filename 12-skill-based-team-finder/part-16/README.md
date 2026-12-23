# Part 16: Search, filters and pagination

**Project:** Skill-Based Team Finder | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help students find ideas and invites quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter with a dropdown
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

Open http://127.0.0.1:8000/ideas/?q=design in your browser.

## Build it yourself, step by step

1. Read `q` and `topic` from `request.GET` in `idea_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 4 ideas per page.
4. Create `_pagination.html`.
5. Add an answer filter to the invites page.

## Files in this part

| File | Status |
|---|---|
| `teams/templates/teams/_pagination.html` | new |
| `teams/templates/teams/idea_list.html` | changed |
| `teams/templates/teams/invite_list.html` | changed |
| `teams/views.py` | changed |

## Code explained

### Search and filter

`teams/views.py`

```python
query = request.GET.get("q", "").strip()
topic = request.GET.get("topic", "")
if query:
    ideas = ideas.filter(
        Q(title__icontains=query)
        | Q(summary__icontains=query)
        | Q(skills__name__icontains=query)
    ).distinct()
if topic:
    ideas = ideas.filter(topic=topic)
page = Paginator(ideas, 4).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- `skills__name` searches in the connected skills.
- `distinct()` removes repeated rows.

### Filter invites

`teams/views.py`

```python
status = request.GET.get("status", "")
if status:
    invites = invites.filter(status=status)
```

- An empty value shows all invites.
- The same rule works for received and sent invites.

### Page links

`teams/templates/teams/_pagination.html`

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

- Searching `design` shows only ideas that need a design skill
- `/ideas/` shows 4 ideas and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The same idea appears three times | Add `.distinct()` after searching in connected skills. |
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| The list is empty after the change | Loop over `page`, not `ideas`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
