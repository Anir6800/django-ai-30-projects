# Part 15: Save results and show history

**Project:** AI Resume Skill-Gap Analyzer | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every analysis so students can open old results and see their progress.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Read related tables quickly

## The idea in simple words

A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **select_related:** Reads linked rows in one database query.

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

Open http://127.0.0.1:8000/analyze/ in your browser.

## Build it yourself, step by step

1. Create the `Analysis` model and migrate.
2. Write `services/analysis.py`.
3. Make the `analyze` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `analyzer/admin.py` | changed |
| `analyzer/migrations/0004_analysis.py` | new |
| `analyzer/models.py` | changed |
| `analyzer/services/analysis.py` | new |
| `analyzer/templates/analyzer/analysis_detail.html` | new |
| `analyzer/templates/analyzer/analysis_list.html` | new |
| `analyzer/templates/analyzer/analyze.html` | changed |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |

## Code explained

### One function for the full job

`analyzer/services/analysis.py`

```python
def run_analysis(user, resume, job):
    result = compare(resume.text, job.description, Skill.objects.all())
    advice, source = get_advice(job.title, result)
    return Analysis.objects.create(
        owner=user, resume=resume, job=job,
        advice=advice, advice_source=source, **result,
    )
```

- Compare, get advice, save.
- `**result` fills score, matched, missing and extra.

### A very short view

`analyzer/views.py`

```python
def analyze(request):
    form = AnalyzeForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        analysis = run_analysis(request.user, **form.cleaned_data)
        return redirect("analysis_detail", pk=analysis.pk)
    return render(request, "analyzer/analyze.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved result.

### Fast history

`analyzer/views.py`

```python
def analysis_list(request):
    analyses = request.user.analyses.select_related("job", "resume")
    return render(request, "analyzer/analysis_list.html", {"analyses": analyses})
```

- Only the user's own results are read.
- `select_related` avoids one extra query per row.

## Expected output

- After Analyze you go to a saved result page
- History lists every result with its score
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: analyzer_analysis` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Use `request.user.analyses`, not `Analysis.objects.all()`. |
| Deleting a resume also removes its results | This is what `CASCADE` does. It is expected here. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. What does CASCADE mean?

   <details><summary>Answer</summary>When the parent row is deleted, its linked rows are deleted too.</details>

3. Why use select_related?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
