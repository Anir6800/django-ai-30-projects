# Part 16: Search, filters and pagination

**Project:** Digital Recipe Notebook | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a recipe by its name, an ingredient or the meal.

After this part you can:

- Search in a linked table
- Filter by meal and status
- Split a long list into pages

## The idea in simple words

A good recipe notebook has coloured tabs for breakfast and dinner, and an index at the end. Tabs are our filters, the index is our search, and page numbers are the paginator.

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

1. Read `q` and `meal` from `request.GET`.
2. Filter with `Q` objects and `distinct()`.
3. Use `Paginator` with 6 recipes per page.
4. Create `_pagination.html`.
5. Add a status filter to the shopping lists.

## Files in this part

| File | Status |
|---|---|
| `notebook/templates/notebook/_pagination.html` | new |
| `notebook/templates/notebook/recipe_list.html` | changed |
| `notebook/templates/notebook/shopping_list.html` | changed |
| `notebook/views.py` | changed |

## Code explained

### Search in two tables

`notebook/views.py`

```python
query = request.GET.get("q", "").strip()
meal = request.GET.get("meal", "")
if query:
    # distinct() is needed, because one recipe can match with several ingredients.
    recipes = recipes.filter(
        Q(title__icontains=query) | Q(ingredients__name__icontains=query)
    ).distinct()
if meal in dict(MEALS):
    recipes = recipes.filter(meal=meal)
page = Paginator(recipes, 6).get_page(request.GET.get("page"))
```

- `ingredients__name` looks inside the linked ingredient rows.
- `distinct()` stops the same recipe from appearing twice.

### Cut into pages

`notebook/views.py`

```python
page = Paginator(recipes, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "meal": meal, "meals": MEALS}
return render(request, "notebook/recipe_list.html", context)
```

- Each page has 6 recipes.
- `get_page` also handles wrong page numbers safely.

### Page links

`notebook/templates/notebook/_pagination.html`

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
- The search word stays when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The same recipe is there twice | Add `.distinct()` after a search in linked rows. |
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
