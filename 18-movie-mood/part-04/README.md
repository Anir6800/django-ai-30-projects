# Part 04: Static files and home page design

**Project:** Movie Mood Recommendation App | **Day 4 of 21** | Slides: `lesson-04.pptx` | Task: `TASK.txt`

## Goal

Add your own CSS file and make the app look like a dark cinema.

After this part you can:

- Store CSS as a static file
- Load it in the base template
- Design a cinema sign and a strip of film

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

1. Create `movies/static/movies/style.css`.
2. Add `{% load static %}` at the top of `base.html`.
3. Add `data-bs-theme="dark"` to the html tag, so Bootstrap uses dark colours.
4. Link the fonts and your CSS after the Bootstrap link.
5. Redesign `home.html` with a lit sign and a strip of film.

## Files in this part

| File | Status |
|---|---|
| `movies/static/movies/style.css` | new |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/home.html` | changed |
| `movies/views.py` | changed |

## Code explained

### Our colours

`movies/static/movies/style.css`

```css
:root {
  --brand: #c1121f;
  --brand-dark: #6a040f;
  --soft: #2a1a1d;
  --light: #ffcf56;
  --hall: #120d10;
}
```

- Colours are saved once in `:root`.
- Use them anywhere with `var(--brand)`.

### The sign with lights

`movies/static/movies/style.css`

```css
.marquee {
  padding: 3rem 2rem; border: 10px dotted var(--light); border-radius: 1rem;
  background: #fff8e7; color: #1b1215; text-align: center;
  box-shadow: 0 0 60px rgb(255 207 86 / 35%);
}
```

- A thick dotted border looks like small light bulbs.
- `box-shadow` makes the warm light around the sign.

### Steps on a strip of film

`movies/templates/movies/home.html`

```html
<ol class="film">
  {% for step in steps %}
  <li>
    <h2 class="h3">Scene {{ forloop.counter }}: {{ step.title }}</h2>
    <p class="mb-0">{{ step.text }}</p>
  </li>
  {% endfor %}
</ol>
```

- `forloop.counter` gives 1, 2, 3 for the scene number.
- CSS draws the holes of the film strip.

## Expected output

- The page is dark, with a red curtain above the menu
- The headline is on a cinema sign with yellow lights
- Three scenes are on one strip of film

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
