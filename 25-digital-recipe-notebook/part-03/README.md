# Part 03: Templates and Bootstrap layout

**Project:** Digital Recipe Notebook | **Day 3 of 20** | Slides: `lesson-03.pptx` | Task: `TASK.txt`

## Goal

Move the HTML out of Python into templates and add a Bootstrap menu shared by all pages.

After this part you can:

- Create a base template
- Extend it in other pages
- Send data from a view to a template

## The idea in simple words

base.html is like a printed letterhead. The top and bottom are always the same, and each page only fills in the middle.

- **Template:** An HTML file with special Django tags inside.
- **Template inheritance:** A page extends base.html and fills only its blocks.
- **Context:** The dictionary of values a view gives to its template.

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
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Create the folder `notebook/templates/notebook/`.
2. Create `base.html` with the Bootstrap link and menu.
3. Create `home.html` and `about.html` that extend it.
4. Change both views to use `render`.

## Files in this part

| File | Status |
|---|---|
| `notebook/templates/notebook/about.html` | new |
| `notebook/templates/notebook/base.html` | new |
| `notebook/templates/notebook/home.html` | new |
| `notebook/views.py` | changed |

## Code explained

### Send data to a page

`notebook/views.py`

```python
def home(request):
    steps = ["Write your recipes", "Plan the week", "Get one shopping list"]
    return render(request, "notebook/home.html", {"steps": steps})
```

- `render` joins a template with data.
- The dictionary key `steps` becomes a variable in the template.

### Use the data

`notebook/templates/notebook/home.html`

```html
{% extends "notebook/base.html" %}

{% block content %}
<h1>Your recipes and shopping list in one place</h1>
<p class="lead">Write recipes, plan meals and get one shopping list.</p>
<ul>
  {% for step in steps %}
    <li>{{ step }}</li>
  {% endfor %}
</ul>
{% endblock %}
```

- `{% extends %}` must be the first line.
- `{% for %}` repeats HTML for every item.
- `{{ step }}` prints one value.

### The empty space in base.html

`notebook/templates/notebook/base.html`

```html
<main class="container py-4">
  {% block content %}{% endblock %}
</main>
```

- Child pages put their content inside this block.
- The menu above it is written only once.

## Expected output

- Both pages have the same dark menu
- The home page lists three steps
- Clicking About changes the page

![Part 3 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `TemplateDoesNotExist` | The path must be `notebook/templates/notebook/home.html`. The name notebook appears twice. |
| Page has no Bootstrap style | Check your internet connection and the CDN link. |
| `{{ step }}` shows nothing | The name in the context must match the name in the template. |

## Quick quiz

1. Which tag reuses base.html?

   <details><summary>Answer</summary>{% extends %}</details>

2. How do we print a variable?

   <details><summary>Answer</summary>With double curly braces: {{ name }}</details>

3. Why is notebook written twice in the template path?

   <details><summary>Answer</summary>So templates from different apps with the same file name do not mix.</details>

---

Next: [Part 04](../part-04/README.md)
