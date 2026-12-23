# Part 04: Static files and home page design

**Project:** AI Resume Skill-Gap Analyzer | **Day 4 of 21** | Slides: `lesson-04.pptx` | Task: `TASK.txt`

## Goal

Add your own CSS file and make the app look like a printed CV.

After this part you can:

- Store CSS as a static file
- Load it in the base template
- Design a CV page with a side column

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

1. Create `analyzer/static/analyzer/style.css`.
2. Add `{% load static %}` at the top of `base.html`.
3. Link the fonts and your CSS after the Bootstrap link.
4. Put the menu and the page inside `<div class="sheet">`.
5. Redesign `home.html` with steps on the left and skills on the right.

## Files in this part

| File | Status |
|---|---|
| `analyzer/static/analyzer/style.css` | new |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/templates/analyzer/home.html` | changed |
| `analyzer/views.py` | changed |

## Code explained

### Our colours

`analyzer/static/analyzer/style.css`

```css
:root {
  --brand: #b45309;
  --brand-dark: #1e2a3a;
  --soft: #fdf6ec;
  --ink: #26303b;
  --line: #d9d2c5;
}
```

- Colours are saved once in `:root`.
- Use them anywhere with `var(--brand)`.

### The side column

`analyzer/static/analyzer/style.css`

```css
@media (min-width: 992px) {
  .sheet { display: grid; grid-template-columns: 250px 1fr; }
  .navbar { padding: 2.2rem 1rem; }
  .navbar > .container,
  .navbar .navbar-collapse { display: block !important; padding: 0; }
  .navbar .navbar-nav { flex-direction: column; margin: 1.5rem 0; }
  .site-footer { grid-column: 2; }
  .navbar-nav .nav-link { padding: .5rem .6rem; border-left: 3px solid transparent; }
  .navbar-nav .nav-link:hover { border-color: #f59e0b; background: #33425a; }
  main { padding: 2.5rem 3rem !important; }
```

- On a wide screen, `grid` puts the menu on the left and the page on the right.
- On a phone, the normal Bootstrap menu stays.

### Steps like a work history

`analyzer/templates/analyzer/home.html`

```html
<ol class="history">
  {% for step in steps %}
  <li>
    <strong>{{ step.title }}</strong>
    <div>{{ step.text }}</div>
  </li>
  {% endfor %}
</ol>
```

- The loop makes one list item for each step.
- CSS adds the line and the small circles.

## Expected output

- The app looks like a white CV page on a desk
- The menu is a dark column on the left
- An example skill list and a stamp are on the right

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
