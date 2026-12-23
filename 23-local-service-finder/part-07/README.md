# Part 07: List and detail pages

**Project:** Local Service Finder | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read providers from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/providers/ in your browser.

## Build it yourself, step by step

1. Write `provider_list` and `provider_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `provider_list.html` and `provider_detail.html`.
4. Add a Providers link to the menu.

## Files in this part

| File | Status |
|---|---|
| `services_app/templates/services_app/base.html` | changed |
| `services_app/templates/services_app/home.html` | changed |
| `services_app/templates/services_app/provider_detail.html` | new |
| `services_app/templates/services_app/provider_list.html` | new |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### Two database views

`services_app/views.py`

```python
def provider_list(request):
    providers = Provider.objects.all()
    return render(request, "services_app/provider_list.html", {"providers": providers})


def provider_detail(request, pk):
    provider = get_object_or_404(Provider, pk=pk)
    return render(request, "services_app/provider_detail.html", {"provider": provider})
```

- `objects.all()` reads every provider.
- `get_object_or_404` finds one provider or shows a 404.

### A URL with a number

`services_app/urls.py`

```python
path("providers/", views.provider_list, name="provider_list"),
path("providers/<int:pk>/", views.provider_detail, name="provider_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each provider

`services_app/templates/services_app/provider_list.html`

```html
{% for provider in providers %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ provider.name }}</h2>
      <p class="text-secondary mb-2">
        {{ provider.get_category_display }}, {{ provider.area.name }}
      </p>
      <p>{{ provider.about|truncatewords:12 }}</p>
      <p class="mb-2"><strong>Rs {{ provider.rate }}</strong> per hour</p>
      <a href="{% url 'provider_detail' provider.pk %}">Read more</a>
    </div>
  </div>
</div>
```

- `get_category_display` shows the readable name of a choice.
- `provider.area.name` follows the link to the Area table.

## Expected output

- `/providers/` shows 24 provider cards
- Read more shows price and experience, but not the phone number
- `/providers/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the row number: `{% url 'provider_detail' provider.pk %}`. |
| `provider_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
