# Part 04: Static files and home page design

**Project:** AI Travel Day Planner | **Day 4 of 21** | Slides: `lesson-04.pptx` | Task: `TASK.txt`

## Goal

Add your own CSS file and make the app look like an airport with a boarding pass.

After this part you can:

- Store CSS as a static file
- Load it in the base template
- Design a boarding pass and a route line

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

1. Create `travel/static/travel/style.css`.
2. Add `{% load static %}` at the top of `base.html`.
3. Link the fonts and your CSS after the Bootstrap link.
4. Style the menu like a black airport board.
5. Redesign `home.html` with a boarding pass and a route line.

## Files in this part

| File | Status |
|---|---|
| `travel/static/travel/style.css` | new |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/home.html` | changed |
| `travel/views.py` | changed |

## Code explained

### Our colours

`travel/static/travel/style.css`

```css
:root {
  --brand: #0b5cab;
  --brand-dark: #0a2540;
  --soft: #e3f1fb;
  --sun: #ffd23f;
  --sky: #bfe0f5;
}
```

- Colours are saved once in `:root`.
- Use them anywhere with `var(--brand)`.

### The ticket

`travel/static/travel/style.css`

```css
.ticket-stub {
  position: relative; width: 15rem; padding: 2rem 1.5rem; border-left: 3px dashed #9db7cc;
  border-radius: 0 1rem 1rem 0; background: var(--brand); color: white;
}
/* Two half circles that look like holes in the paper */
.ticket-stub::before, .ticket-stub::after {
  content: ""; position: absolute; left: -.95rem; width: 1.75rem; height: 1.75rem;
  border-radius: 50%; background: #d3eaf8;
}
.ticket-stub::before { top: -.9rem; }
.ticket-stub::after { bottom: -.9rem; }
```

- A dashed line shows where to tear the ticket.
- `::before` and `::after` draw two round holes without extra HTML.

### Steps on a flight route

`travel/templates/travel/home.html`

```html
<ol class="route">
  {% for step in steps %}
  <li>
    <h2 class="h4">{{ step.title }}</h2>
    <p class="mb-0">{{ step.text }}</p>
  </li>
  {% endfor %}
</ol>
```

- The loop makes one stop for each step.
- CSS draws the dashed line and the circles.

## Expected output

- The menu looks like a black airport board with a yellow line
- The headline is on a boarding pass with a blue stub
- Three steps are on one dashed route line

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
