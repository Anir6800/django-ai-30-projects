# Part 07: List and detail pages

**Project:** Skill-Based Team Finder | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read ideas from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/ideas/ in your browser.

## Build it yourself, step by step

1. Write `idea_list` and `idea_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `idea_list.html` and `idea_detail.html`.
4. Add a Ideas link to the menu.

## Files in this part

| File | Status |
|---|---|
| `teams/templates/teams/base.html` | changed |
| `teams/templates/teams/home.html` | changed |
| `teams/templates/teams/idea_detail.html` | new |
| `teams/templates/teams/idea_list.html` | new |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Two database views

`teams/views.py`

```python
def idea_list(request):
    ideas = ProjectIdea.objects.all()
    return render(request, "teams/idea_list.html", {"ideas": ideas})


def idea_detail(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    return render(request, "teams/idea_detail.html", {"idea": idea})
```

- `objects.all()` reads every idea.
- `get_object_or_404` finds one idea or shows a 404.

### A URL with a number

`teams/urls.py`

```python
path("ideas/", views.idea_list, name="idea_list"),
path("ideas/<int:pk>/", views.idea_detail, name="idea_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show the skills of one idea

`teams/templates/teams/idea_detail.html`

```html
{% for skill in idea.skills.all %}
  <span class="badge text-bg-light border">{{ skill }}</span>
{% endfor %}
```

- `idea.skills.all` reads the connected skills.
- Each skill becomes one small badge.

## Expected output

- `/ideas/` shows six idea cards
- Read more opens the full idea with its skills
- `/ideas/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'idea_detail' idea.pk %}`. |
| `idea_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
