# Part 15: Save monthly reports

**Project:** Personal Expense Insight Tool | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save a report with its tips, so users can look back at old months.

After this part you can:

- Save a dictionary with JSONField
- Move shared logic to a service
- Build a history page

## The idea in simple words

A school report card is a picture of one term. Later marks do not change the old card. Our saved report also stays the same when you edit an expense.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Snapshot:** A copy of the numbers at one moment. It does not change later.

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

Open http://127.0.0.1:8000/insights/ in your browser.

## Build it yourself, step by step

1. Create the `Report` model and migrate.
2. Write `services/reports.py`.
3. Save a report in the `insights` view on POST.
4. Add list, detail and delete pages.
5. Add a History link to the menu.

## Files in this part

| File | Status |
|---|---|
| `expenses/admin.py` | changed |
| `expenses/migrations/0004_report.py` | new |
| `expenses/models.py` | changed |
| `expenses/services/reports.py` | new |
| `expenses/templates/expenses/base.html` | changed |
| `expenses/templates/expenses/insights.html` | changed |
| `expenses/templates/expenses/report_detail.html` | new |
| `expenses/templates/expenses/report_list.html` | new |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |

## Code explained

### What we save

`expenses/models.py`

```python
class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    month = models.DateField()  # always the first day of the month
    data = models.JSONField()
    tips = models.TextField()
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `data` keeps all numbers of the month.
- `month` is always day 1, so it is easy to compare.

### One function for the full job

`expenses/services/reports.py`

```python
def run_report(user, month):
    data = month_insights(user, month)
    tips, source = saving_tips(data)
    return Report.objects.create(
        owner=user, month=month, data=data, tips=tips, source=source,
    )
```

- Calculate, get tips, save.

### Show or save

`expenses/views.py`

```python
def insights(request):
    form = MonthForm(request.POST or request.GET or None, user=request.user)
    context = {"form": form}
    if form.is_valid():
        month = form.cleaned_data["month"]
        if request.method == "POST":
            report = run_report(request.user, month)
            return redirect("report_detail", pk=report.pk)
        context["result"] = {"data": month_insights(request.user, month)}
    return render(request, "expenses/insights.html", context)
```

- GET only shows the numbers.
- POST saves a report and opens it.

## Expected output

- Save report with tips opens a saved report
- History lists the month, the total and the budget result
- An old report does not change when you edit an expense

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: expenses_report` | Run `makemigrations` and `migrate`. |
| Reports of all users are visible | Use `request.user.reports`, not `Report.objects.all()`. |
| `Object of type Decimal is not JSON serializable` | Use `float` for money before you save it as JSON. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save the numbers and not calculate them again?

   <details><summary>Answer</summary>The report must show the numbers from the day it was made.</details>

3. Why is the work in a service and not in the view?

   <details><summary>Answer</summary>The API can use the same function later.</details>

---

Next: [Part 16](../part-16/README.md)
