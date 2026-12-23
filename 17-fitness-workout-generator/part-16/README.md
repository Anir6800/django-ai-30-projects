# Part 16: Search, filters and pagination

**Project:** AI Fitness Workout Generator | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Find exercises by word, area, equipment and sore area, and show six on each page.

After this part you can:

- Use a form for GET filters
- Filter a JSON list with Python
- Split a long list into pages

## The idea in simple words

A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.

- **Query string:** The part of an address after `?`, such as `?q=music&page=2`.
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

Open http://127.0.0.1:8000/exercises/?q=wall in your browser.

## Build it yourself, step by step

1. Create `FilterForm` with four optional fields.
2. Write the `apply` method.
3. Use `Paginator` with 6 exercises per page.
4. Create `_pagination.html`.
5. Show the form above the cards.

## Files in this part

| File | Status |
|---|---|
| `fitness/forms.py` | changed |
| `fitness/templates/fitness/_pagination.html` | new |
| `fitness/templates/fitness/exercise_list.html` | changed |
| `fitness/views.py` | changed |

## Code explained

### One step for each filter

`fitness/forms.py`

```python
def apply(self, exercises):
    data = self.cleaned_data if self.is_valid() else {}
    if data.get("q"):
        exercises = exercises.filter(
            Q(name__icontains=data["q"]) | Q(how_to__icontains=data["q"]))
    for field in ["muscle", "equipment"]:
        if data.get(field):
            exercises = exercises.filter(**{field: data[field]})
    if data.get("sore"):
        exercises = [e for e in exercises if data["sore"] not in e.avoid_for]
    return exercises
```

- `**{field: value}` builds the filter from the field name.
- The sore area is checked in Python, because it is a JSON list.

### A short view

`fitness/views.py`

```python
form = FilterForm(request.GET)
exercises = form.apply(Exercise.objects.visible_to(request.user))
page = Paginator(exercises, 6).get_page(request.GET.get("page"))
return render(request, "fitness/exercise_list.html", {"page": page, "form": form})
```

- Filter first, then cut into pages.
- Only samples and own exercises are searched.

### Page links

`fitness/templates/fitness/_pagination.html`

```html
{% for number in page.paginator.page_range %}
<li class="page-item {% if number == page.number %}active{% endif %}">
  <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
</li>
{% endfor %}
```

- `{% querystring %}` changes only the page number.
- The search word stays in the address.

## Expected output

- Searching `wall` shows only exercises with this word
- Choosing a sore knee hides knee exercises
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `exercises`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
