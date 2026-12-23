# Part 15: Save reports and history

**Project:** AI News Summary and Bias Detector | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every report, so the user can compare stories and open old results.

After this part you can:

- Save lists and dictionaries with JSONField
- Put one full job in a service function
- Show and delete old reports

## The idea in simple words

A doctor writes each visit in your file. Next time, the doctor compares the new numbers with the old ones. My reports is such a file for the stories you read.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Snapshot:** A saved copy. The report does not change when the article is edited later.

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

Open http://127.0.0.1:8000/reports/ in your browser.

## Build it yourself, step by step

1. Create the `Report` model and migrate.
2. Write `services/reports.py`.
3. Change `article_check` to save and redirect.
4. Add list, detail and delete pages. Remove `article_check.html`.
5. Add My reports to the menu.

## Files in this part

| File | Status |
|---|---|
| `news/admin.py` | changed |
| `news/migrations/0003_report.py` | new |
| `news/models.py` | changed |
| `news/services/reports.py` | new |
| `news/templates/news/base.html` | changed |
| `news/templates/news/report_detail.html` | new |
| `news/templates/news/report_list.html` | new |
| `news/urls.py` | changed |
| `news/views.py` | changed |

## Code explained

### Check and save

`news/services/reports.py`

```python
def create_report(user, article, use_ai):
    points, source = get_summary(article.text, use_ai)
    pieces = signs.split_signs(article.text)
    found = [piece for piece in pieces if piece["kind"]]
    return Report.objects.create(
        owner=user, article=article, points=points, source=source, pieces=pieces,
        counts=signs.count_kinds(found),
        rate=signs.signs_per_100_words(len(found), article.text),
    )
```

- The summary comes from Gemini or from our own code.
- The signs always come from our own word lists.
- `pieces` is a snapshot of the marked story.

### A short view

`news/views.py`

```python
def article_check(request, pk):
    article = get_object_or_404(Article.objects.visible_to(request.user), pk=pk)
    # A checkbox is sent only when it is ticked.
    report = create_report(request.user, article, use_ai="use_ai" in request.POST)
    return redirect("report_detail", pk=report.pk)
```

- The service does the work.
- A redirect stops a second report when the page is refreshed.

### Calculate when needed

`news/models.py`

```python
@property
def sign_count(self):
    return sum(self.counts.values())
```

- `sign_count` is used like a field in templates.
- It adds the numbers of all four kinds.

## Expected output

- Check this story opens a saved report
- My reports shows signs in every 100 words
- Another user cannot open your report

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: news_report` | Run `makemigrations` and `migrate`. |
| `405 Method Not Allowed` | Check this story must be a POST form, not a link. |
| Refresh makes a new report | Redirect after saving. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save a snapshot?

   <details><summary>Answer</summary>The article can change, but the old report must stay correct.</details>

3. Is a property saved in the database?

   <details><summary>Answer</summary>No. It is calculated each time.</details>

---

Next: [Part 16](../part-16/README.md)
