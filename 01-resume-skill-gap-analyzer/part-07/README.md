# Part 07: List and detail pages

**Project:** AI Resume Skill-Gap Analyzer | **Day 7 of 21** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read jobs from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/jobs/ in your browser.

## Build it yourself, step by step

1. Write `job_list` and `job_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `job_list.html` and `job_detail.html`.
4. Add a Jobs link to the menu.

## Files in this part

| File | Status |
|---|---|
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/templates/analyzer/home.html` | changed |
| `analyzer/templates/analyzer/job_detail.html` | new |
| `analyzer/templates/analyzer/job_list.html` | new |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |

## Code explained

### Two database views

`analyzer/views.py`

```python
def job_list(request):
    jobs = JobDescription.objects.all()
    return render(request, "analyzer/job_list.html", {"jobs": jobs})


def job_detail(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    return render(request, "analyzer/job_detail.html", {"job": job})
```

- `objects.all()` reads every job.
- `get_object_or_404` finds one job or shows a 404.

### A URL with a number

`analyzer/urls.py`

```python
path("jobs/", views.job_list, name="job_list"),
path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each job

`analyzer/templates/analyzer/job_list.html`

```html
{% for job in jobs %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ job.title }}</h2>
      <p class="text-secondary mb-2">{{ job.company|default:"Company not given" }}</p>
      <p>{{ job.description|truncatewords:18 }}</p>
      <a href="{% url 'job_detail' job.pk %}">Read more</a>
    </div>
```

- `truncatewords:18` shows only the start.
- `{% url %}` builds the link with the job's number.

## Expected output

- `/jobs/` shows five job cards
- Read more opens the full job
- `/jobs/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the job number: `{% url 'job_detail' job.pk %}`. |
| `job_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
