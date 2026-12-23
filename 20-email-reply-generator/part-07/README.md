# Part 07: List and detail pages

**Project:** AI Email Reply Generator | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read email templates from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/templates/ in your browser.

## Build it yourself, step by step

1. Write `email_template_list` and `email_template_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `email_template_list.html` and `email_template_detail.html`.
4. Add a Templates link to the menu.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/email_template_detail.html` | new |
| `mailhelper/templates/mailhelper/email_template_list.html` | new |
| `mailhelper/templates/mailhelper/home.html` | changed |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### Two database views

`mailhelper/views.py`

```python
def email_template_list(request):
    context = {"templates": EmailTemplate.objects.all()}
    return render(request, "mailhelper/email_template_list.html", context)


def email_template_detail(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk)
    context = {"template": template}
```

- `objects.all()` reads every email template.
- `get_object_or_404` finds one email template or shows a 404.

### A URL with a number

`mailhelper/urls.py`

```python
path("templates/", views.email_template_list, name="email_template_list"),
path("templates/<int:pk>/", views.email_template_detail, name="email_template_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each email template

`mailhelper/templates/mailhelper/email_template_list.html`

```html
{% for template in templates %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ template.name }}</h2>
      <p class="text-secondary mb-2">For: {{ template.get_intent_display }}</p>
      <p>{{ template.body|truncatewords:16 }}</p>
      <a href="{% url 'email_template_detail' template.pk %}">Read more</a>
    </div>
```

- The loop makes one card for every row.
- `{% url %}` builds the link with the row's number.

## Expected output

- `/templates/` shows six template cards
- Read more opens the full text
- `/templates/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'email_template_detail' template.pk %}`. |
| `email_template_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
