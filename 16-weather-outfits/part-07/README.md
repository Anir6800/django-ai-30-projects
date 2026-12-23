# Part 07: List and detail pages

**Project:** Weather-Based Outfit Recommender | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read items from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

The list page is your open cupboard, where you see everything at once. The detail page is when you take one shirt out and look at its label. The number (pk) is printed on that label.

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
3. Create `item_list.html` and `item_detail.html`.
4. Add colour dots in `style.css`.
5. Add a Wardrobe link to the menu.

## Files in this part

| File | Status |
|---|---|
| `outfits/static/outfits/style.css` | changed |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/home.html` | changed |
| `outfits/templates/outfits/item_detail.html` | new |
| `outfits/templates/outfits/item_list.html` | new |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### Two database views

`outfits/views.py`

```python
def item_list(request):
    items = ClothingItem.objects.all()
    return render(request, "outfits/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    return render(request, "outfits/item_detail.html", {"item": item})
```

- `objects.all()` reads every item.
- `get_object_or_404` finds one item or shows a 404.

### A URL with a number

`outfits/urls.py`

```python
path("items/", views.item_list, name="item_list"),
path("items/<int:pk>/", views.item_detail, name="item_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show one item

`outfits/templates/outfits/item_detail.html`

```html
<h1 class="h3"><span class="dot dot-{{ item.colour }}"></span> {{ item.name }}</h1>
<p class="text-secondary">{{ item.get_kind_display }} | {{ item.get_colour_display }}</p>
<p>Warmth: {{ item.get_warmth_display }}<br>
  Rain-safe: {{ item.rain_safe|yesno:"Yes,No" }}</p>
```

- `get_colour_display` shows Blue, not the saved word blue.
- `yesno` changes True and False to words that people read.
- The dot gets its colour from a CSS class.

## Expected output

- `/items/` shows 25 cards with colour dots
- Read more opens the item with warmth and occasions
- `/items/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'item_detail' item.pk %}`. |
| `item_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
