# Part 15: Save reports and show history

**Project:** Code Explanation and Debug Tool | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every check so students can open old reports and see how their code improves.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Read related tables quickly

## The idea in simple words

A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Copy of data:** The report keeps its own copy of the code, so old line numbers stay correct.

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

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Create the `Report` model and migrate.
2. Write `services/reports.py`.
3. Make the `check_snippet` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `codehelper/admin.py` | changed |
| `codehelper/migrations/0003_report.py` | new |
| `codehelper/models.py` | changed |
| `codehelper/services/reports.py` | new |
| `codehelper/templates/codehelper/base.html` | changed |
| `codehelper/templates/codehelper/check.html` | changed |
| `codehelper/templates/codehelper/report_detail.html` | new |
| `codehelper/templates/codehelper/report_list.html` | new |
| `codehelper/urls.py` | changed |
| `codehelper/views.py` | changed |

## Code explained

### One function for the full job

`codehelper/services/reports.py`

```python
def run_report(user, snippet):
    tree, problems = check_code(snippet.code)
    explanation, source = get_explanation(snippet.code, tree, problems)
    return Report.objects.create(
        owner=user, snippet=snippet, code=snippet.code,
        score=health_score(problems), problems=problems,
        explanation=explanation, source=source,
    )
```

- Check, explain, save.
- The problems are saved as a JSON list.

### A very short view

`codehelper/views.py`

```python
def check_snippet(request):
    form = CheckForm(request.POST or None, user=request.user, initial=request.GET)
    if request.method == "POST" and form.is_valid():
        report = run_report(request.user, form.cleaned_data["snippet"])
        return redirect("report_detail", pk=report.pk)
    return render(request, "codehelper/check.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved report.

### Fast history

`codehelper/views.py`

```python
def report_list(request):
    reports = request.user.reports.select_related("snippet")
    return render(request, "codehelper/report_list.html", {"reports": reports})
```

- Only the user's own reports are read.
- `select_related` avoids one extra query per row.

## Expected output

- After a check you go to a saved report page
- History lists every report with its health score
- Reports are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: codehelper_report` | Run `makemigrations` and `migrate`. |
| Reports of all users are visible | Use `request.user.reports`, not `Report.objects.all()`. |
| Deleting a snippet also removes its reports | This is what `CASCADE` does. It is expected here. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save a copy of the code?

   <details><summary>Answer</summary>The snippet can change later, but the report must match its line numbers.</details>

3. Why use select_related?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
