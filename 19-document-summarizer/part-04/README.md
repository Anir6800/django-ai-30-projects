# Part 04: Static files and home page design

**Project:** Smart Document Summarizer | **Day 4 of 20** | Slides: `lesson-04.pptx` | Task: `TASK.txt`

## Goal

Add your own CSS file and turn the home page into a clean landing page.

After this part you can:

- Store CSS as a static file
- Load it in the base template
- Build a hero section and cards

## The idea in simple words

Templates are the walls of a house and static files are the paint. You can repaint without building the walls again.

- **Static file:** A file that is the same for every visitor: CSS, JavaScript or a logo.
- **Bootstrap grid:** A row has 12 columns. `col-md-4` takes 4, so three cards fit side by side.
- **CSS variable:** A named value such as `--brand`. Change it once and the whole site changes.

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

1. Create `docs/static/docs/style.css`.
2. Add `{% load static %}` at the top of `base.html`.
3. Link the CSS after the Bootstrap link.
4. Redesign `home.html` with a hero and three cards.

## Files in this part

| File | Status |
|---|---|
| `docs/static/docs/style.css` | new |
| `docs/templates/docs/base.html` | changed |
| `docs/templates/docs/home.html` | changed |
| `docs/views.py` | changed |

## Code explained

### Brand colours

`docs/static/docs/style.css`

```css
:root {
  --brand: #b45309;
  --brand-dark: #92400e;
  --soft: #fffbeb;
}
```

- Colours are saved once in `:root`.
- Use them anywhere with `var(--brand)`.

### Richer data

`docs/views.py`

```python
def home(request):
    steps = [
        {"title": "Add a document", "text": "PDF, Word, text file or pasted text."},
        {"title": "Choose the length", "text": "Short, medium or long summary."},
        {"title": "Read the summary", "text": "With keywords and questions."},
    ]
    return render(request, "docs/home.html", {"steps": steps})
```

- Each step is now a dictionary.
- The template reads it with `step.title`.

### One card per step

`docs/templates/docs/home.html`

```html
{% for step in steps %}
<div class="col-md-4">
  <div class="card h-100">
    <div class="card-body">
      <div class="step-number mb-3">{{ forloop.counter }}</div>
      <h2 class="h5">{{ step.title }}</h2>
      <p class="mb-0 text-secondary">{{ step.text }}</p>
    </div>
  </div>
</div>
{% endfor %}
```

- `forloop.counter` gives 1, 2, 3.
- `h-100` makes all cards equal in height.

## Expected output

- The menu is dark brown
- A light yellow box shows the headline and button
- Three numbered cards are side by side

![Part 4 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| CSS is not loading | Restart the server after creating the static folder for the first time. |
| Old colours are still showing | Do a hard refresh with Ctrl+F5. |
| `Invalid block tag 'static'` | Add `{% load static %}` at the top of the template. |

## Quick quiz

1. What is a static file?

   <details><summary>Answer</summary>A file that does not change per user, such as CSS.</details>

2. Why must our CSS come after Bootstrap?

   <details><summary>Answer</summary>The later file wins when both style the same thing.</details>

3. How many columns are in one Bootstrap row?

   <details><summary>Answer</summary>12</details>

---

Next: [Part 05](../part-05/README.md)
