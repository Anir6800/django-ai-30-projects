# Part 12: Import expenses from a CSV file

**Project:** Personal Expense Insight Tool | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users import many expenses at once and tell them which lines are wrong.

After this part you can:

- Upload and check a file
- Read a CSV file with Python
- Report mistakes with line numbers

## The idea in simple words

A teacher gets a list of names on paper. She copies the clear names into the register and puts a red mark beside the lines she cannot read. Our import does the same.

- **CSV:** A simple table in a text file. Commas separate the columns. Excel can save it.
- **DictReader:** A Python tool that gives each line as a dictionary with column names.
- **bulk_create:** Saves many rows with one database query, so it is fast.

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

Open http://127.0.0.1:8000/import/ in your browser.

## Build it yourself, step by step

1. Write `services/csv_import.py`.
2. Create `CsvForm` and check the file name and size.
3. Write the `import_csv` view and its URL.
4. Import `samples/expenses.csv`.
5. Import the same file again and read the message.

## Files in this part

| File | Status |
|---|---|
| `expenses/forms.py` | changed |
| `expenses/services/__init__.py` | new |
| `expenses/services/csv_import.py` | new |
| `expenses/templates/expenses/base.html` | changed |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |
| `samples/expenses.csv` | new |

## Code explained

### Good rows and bad rows

`expenses/services/csv_import.py`

```python
rows, problems = [], []
for number, line in lines:
    try:
        rows.append(read_row(line))
    except ValueError as error:
        problems.append(f"Line {number}: {error}")
return rows, problems
```

- `number` is the line in the file, so the user finds the mistake quickly.
- One bad line does not stop the other lines.

### Two ways to write a date

`expenses/services/csv_import.py`

```python
def read_date(text):
    for pattern in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    raise ValueError("the date is not correct")
```

- We try the first pattern and then the second.
- If both fail, the line is reported.

### No duplicates

`expenses/services/csv_import.py`

```python
def save_rows(user, rows):
    """Saves only new rows, so a file can be imported twice. Returns the number."""
    old = set(user.expenses.values_list("date", "note", "amount"))
    new = [row for row in rows if (row["date"], row["note"], row["amount"]) not in old]
    Expense.objects.bulk_create([Expense(owner=user, **row) for row in new])
    return len(new)
```

- `old` has all saved expenses of this user.
- Only new rows are saved.

## Expected output

- The first import says `34 new expenses, 0 already saved`
- The second import says `0 new expenses, 34 already saved`
- A wrong line shows a yellow message with its line number

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The file is always empty | The form needs `enctype="multipart/form-data"` and the view needs `request.FILES`. |
| `Please save the file as CSV UTF-8` | In Excel, choose Save As and then CSV UTF-8. |
| A new expense is skipped as already saved | The date, note and amount are the same as an old one. Change the note, for example Evening tea. |

## Quick quiz

1. Why do we check the file on the server?

   <details><summary>Answer</summary>A user can send any file, even if the browser shows only CSV files.</details>

2. Why do we use Decimal for the amount?

   <details><summary>Answer</summary>It keeps money exact.</details>

3. What happens to an unknown category?

   <details><summary>Answer</summary>It becomes Other, so the expense is not lost.</details>

---

Next: [Part 13](../part-13/README.md)
