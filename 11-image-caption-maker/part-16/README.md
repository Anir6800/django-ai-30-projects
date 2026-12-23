# Part 16: Search, filters and pagination

**Project:** Image Caption and Hashtag Maker | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a post quickly, even when there are hundreds.

After this part you can:

- Search in several fields
- Filter by mood
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=food&mood=proud`.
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

Open http://127.0.0.1:8000/posts/?q=food in your browser.

## Build it yourself, step by step

1. Read `q` and `mood` from `request.GET` in `post_list`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 posts per page.
4. Create `_pagination.html`.
5. Add a mood filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `captions/templates/captions/_pagination.html` | new |
| `captions/templates/captions/post_list.html` | changed |
| `captions/templates/captions/suggestion_list.html` | changed |
| `captions/views.py` | changed |

## Code explained

### Search and filter

`captions/views.py`

```python
if query:
    posts = posts.filter(
        Q(title__icontains=query)
        | Q(caption__icontains=query)
        | Q(hashtags__icontains=query)
        | Q(topic__name__icontains=query)
    )
if mood:
    posts = posts.filter(mood=mood)
```

- `|` between `Q` objects means OR.
- `topic__name` looks inside the linked Topic table.
- Both filters work together.

### Six posts on each page

`captions/views.py`

```python
page = Paginator(posts, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "mood": mood, "moods": MOODS}
return render(request, "captions/post_list.html", context)
```

- `get_page` also handles wrong page numbers safely.
- The chosen values go back to the page, so the form remembers them.

### Page links

`captions/templates/captions/_pagination.html`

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

- Searching `biryani` shows only the lunch post
- `/posts/` shows 6 posts and page numbers below them
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `posts`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does topic__name__icontains do?

   <details><summary>Answer</summary>It searches in the name of the linked topic.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
