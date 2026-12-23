# Part 16: Search, filters and pagination

**Project:** AI Food Recipe Finder | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a recipe quickly by word, diet and cooking time.

After this part you can:

- Search in several fields
- Combine filters
- Split a long list into pages

## The idea in simple words

A thick cookbook has an index at the back, chapters and page numbers. Search is the index, filters are the chapters, and the paginator gives the page numbers.

- **Query string:** The part of an address after `?`, such as `?q=rain&page=2`.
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

Open http://127.0.0.1:8000/recipes/?q=onion in your browser.

## Build it yourself, step by step

1. Read `q`, `diet` and `minutes` from `request.GET`.
2. Filter with `Q` objects and `minutes__lte`.
3. Use `Paginator` with 6 recipes per page.
4. Create `_pagination.html`.
5. Add a match filter to the history page.

## Files in this part

| File | Status |
|---|---|
| `recipes/templates/recipes/_pagination.html` | new |
| `recipes/templates/recipes/recipe_list.html` | changed |
| `recipes/templates/recipes/search_list.html` | changed |
| `recipes/views.py` | changed |

## Code explained

### Search and filter together

`recipes/views.py`

```python
query = request.GET.get("q", "").strip()
diet = request.GET.get("diet", "")
minutes = request.GET.get("minutes", "")
if query:
    recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
if diet in dict(DIETS):
    recipes = recipes.filter(diet=diet)
if minutes in ("15", "30"):
    recipes = recipes.filter(minutes__lte=minutes)
page = Paginator(recipes, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "diet": diet, "minutes": minutes, "diets": DIETS}
```

- `|` between `Q` objects means OR.
- Each filter makes the list smaller.
- Only known diet values are used.

### Cut into pages

`recipes/views.py`

```python
page = Paginator(recipes, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "diet": diet, "minutes": minutes, "diets": DIETS}
return render(request, "recipes/recipe_list.html", context)
```

- Each page has 6 recipes.
- `get_page` also handles wrong page numbers safely.

### Page links

`recipes/templates/recipes/_pagination.html`

```html
{% for number in page.paginator.page_range %}
<li class="page-item {% if number == page.number %}active{% endif %}">
  <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
</li>
{% endfor %}
```

- `{% querystring %}` changes only the page number.
- The search word and filters stay in the address.

## Expected output

- Searching `onion` shows only recipes with onion
- `/recipes/` shows 6 recipes and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `recipes`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
