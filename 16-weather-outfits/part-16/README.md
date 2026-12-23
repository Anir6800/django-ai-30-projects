# Part 16: Search, filters and pagination

**Project:** Weather-Based Outfit Recommender | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find clothes by word, type, occasion and owner.

After this part you can:

- Search by a part of a name
- Combine filters
- Split a long list into pages

## The idea in simple words

In a big clothes shop you go to the men's or women's floor, then to the shirts, then to your size. Each step makes the choice smaller. Filters do the same.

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

Open http://127.0.0.1:8000/items/?kind=shoes in your browser.

## Build it yourself, step by step

1. Read `q`, `kind`, `occasion` and `whose` from `request.GET`.
2. Add one `filter` for each value.
3. Use `Paginator` with 6 items per page.
4. Create `_pagination.html`.
5. Add pages to the history too.

## Files in this part

| File | Status |
|---|---|
| `outfits/templates/outfits/_pagination.html` | new |
| `outfits/templates/outfits/item_list.html` | changed |
| `outfits/templates/outfits/plan_list.html` | changed |
| `outfits/views.py` | changed |

## Code explained

### Search and filter together

`outfits/views.py`

```python
if query:
    items = items.filter(name__icontains=query)
if kind in dict(KINDS):
    items = items.filter(kind=kind)
if occasion in dict(OCCASIONS):
    items = items.filter(occasions__contains=occasion)
if whose == "mine" and request.user.is_authenticated:
    items = items.filter(owner=request.user)
```

- Each filter makes the list smaller.
- Only known words are used.
- Guests have no own clothes, so we check the login.

### Pages and dropdowns

`outfits/views.py`

```python
page = Paginator(items, 6).get_page(request.GET.get("page"))
filters = [
    ("kind", "All types", KINDS, kind),
    ("occasion", "All occasions", OCCASIONS, occasion),
    ("whose", "All clothes", [("mine", "Only my clothes")], whose),
]
```

- Each page has 6 items.
- One list describes all three dropdowns, so the HTML is written only once.

### Page links

`outfits/templates/outfits/_pagination.html`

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

- Searching `blue` shows four items
- `/items/` shows 6 items and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `items`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
