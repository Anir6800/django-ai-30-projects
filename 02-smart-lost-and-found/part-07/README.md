# Part 07: List and detail pages

**Project:** Smart Lost-and-Found Matcher | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read items from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Write `item_list` and `item_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `_kind.html` for the coloured badge.
4. Create `item_list.html` and `item_detail.html`.
5. Add an Items link to the menu.

## Files in this part

| File | Status |
|---|---|
| `lostfound/templates/lostfound/_kind.html` | new |
| `lostfound/templates/lostfound/base.html` | changed |
| `lostfound/templates/lostfound/home.html` | changed |
| `lostfound/templates/lostfound/item_detail.html` | new |
| `lostfound/templates/lostfound/item_list.html` | new |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Two database views

`lostfound/views.py`

```python
def item_list(request):
    items = Item.objects.select_related("place")
    return render(request, "lostfound/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, "lostfound/item_detail.html", {"item": item})
```

- `select_related` reads each item's place in the same query.
- `get_object_or_404` finds one item or shows a 404.

### A URL with a number

`lostfound/urls.py`

```python
path("items/", views.item_list, name="item_list"),
path("items/<int:pk>/", views.item_detail, name="item_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each item

`lostfound/templates/lostfound/item_list.html`

```html
{% include "lostfound/_kind.html" %}
<h2 class="h5 mt-2 mb-1">{{ item.title }}</h2>
<p class="text-secondary mb-2">{{ item.place }} | {{ item.date|date:"d M Y" }}</p>
<p>{{ item.description|truncatewords:12 }}</p>
<a href="{% url 'item_detail' item.pk %}">Read more</a>
```

- `include` adds the small Lost or Found badge.
- `truncatewords:12` shows only the start.
- `{% url %}` builds the link with the item's number.

## Expected output

- `/items/` shows ten item cards
- Lost items have a red badge and found items a green one
- `/items/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the item number: `{% url 'item_detail' item.pk %}`. |
| The page shows `lost`, not `Lost` | Use `item.get_kind_display` to print the readable name. |

## Quick quiz

1. What does get_kind_display do?

   <details><summary>Answer</summary>It prints the readable name of a choice, for example Lost.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
