# Part 07: List and detail pages

**Project:** Online Skill Exchange | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read skills from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/skills/ in your browser.

## Build it yourself, step by step

1. Write `skill_list` and `skill_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `skill_list.html` and `skill_detail.html`.
4. Add a Skills link to the menu.

## Files in this part

| File | Status |
|---|---|
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/home.html` | changed |
| `exchange/templates/exchange/skill_detail.html` | new |
| `exchange/templates/exchange/skill_list.html` | new |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Two database views

`exchange/views.py`

```python
def skill_list(request):
    skills = Skill.objects.all()
    return render(request, "exchange/skill_list.html", {"skills": skills})


def skill_detail(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    return render(request, "exchange/skill_detail.html", {"skill": skill})
```

- `objects.all()` reads every skill.
- `get_object_or_404` finds one skill or shows a 404.

### A URL with a number

`exchange/urls.py`

```python
path("skills/", views.skill_list, name="skill_list"),
path("skills/<int:pk>/", views.skill_detail, name="skill_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each skill

`exchange/templates/exchange/skill_list.html`

```html
{% for skill in skills %}
<div class="col-md-6 col-lg-4">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ skill.name }}</h2>
      <p class="text-secondary mb-2">{{ skill.get_category_display }}</p>
      <p>{{ skill.description|truncatewords:14 }}</p>
      <a href="{% url 'skill_detail' skill.pk %}">Read more</a>
    </div>
```

- `get_category_display` shows the readable name.
- `{% url %}` builds the link with the skill's number.

## Expected output

- `/skills/` shows 16 skill cards from A to Z
- Read more opens the full skill
- `/skills/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'skill_detail' skill.pk %}`. |
| `skill_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
