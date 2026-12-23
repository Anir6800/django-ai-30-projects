# Part 12: Import reviews from a CSV file

**Project:** Fake Product Review Detector | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Upload a CSV file, check every row and save many reviews in one step.

After this part you can:

- Accept a file upload
- Read a CSV file with Python
- Save many rows with bulk_create

## The idea in simple words

Importing is like a train ticket checker. One checker walks through the full coach and looks at every ticket. If one ticket is wrong, the checker tells you the exact seat number.

- **CSV file:** A simple table saved as text. Excel and Google Sheets can both make one.
- **request.FILES:** Uploaded files arrive here, not in request.POST.
- **bulk_create:** Saves many rows with one database query.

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

Open http://127.0.0.1:8000/reviews/import/ in your browser.

## Build it yourself, step by step

1. Create `reviews/services/` with an empty `__init__.py`.
2. Write `services/csv_reader.py`.
3. Create `ImportForm` with size and type checks.
4. Write the `review_import` view and URL.
5. Add an Import CSV button.
6. Test with `samples/sample_reviews.csv`.

## Files in this part

| File | Status |
|---|---|
| `reviews/forms.py` | changed |
| `reviews/services/__init__.py` | new |
| `reviews/services/csv_reader.py` | new |
| `reviews/templates/reviews/review_list.html` | changed |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |
| `samples/sample_reviews.csv` | new |

## Code explained

### Read the table

`reviews/services/csv_reader.py`

```python
reader = csv.DictReader(io.StringIO(content))
if not COLUMNS.issubset(reader.fieldnames or []):
    raise CsvError("The first line must have the columns: product, rating, text.")
rows = list(reader)
```

- `DictReader` turns every line into a dictionary.
- The first line must contain our three column names.

### Check every row

`reviews/services/csv_reader.py`

```python
def check_row(number, row):
    product = (row["product"] or "").strip()
    text = (row["text"] or "").strip()
    rating = (row["rating"] or "").strip()
    if not product or len(product) > 120:
        raise CsvError(f"Review {number}: the product name is missing or too long.")
    if rating not in {"1", "2", "3", "4", "5"}:
        raise CsvError(f"Review {number}: the rating must be 1, 2, 3, 4 or 5.")
    if not 10 <= len(text) <= 5000 or "\x00" in text:
        raise CsvError(f"Review {number}: the text must have 10 to 5000 characters.")
    return {"product": product, "rating": int(rating), "text": text}
```

- The error tells the user which review is wrong.
- Never trust a file, even if your own app made it.

### Save all rows

`reviews/views.py`

```python
def review_import(request):
    form = ImportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        reviews = [Review(owner=request.user, **row) for row in form.rows]
        Review.objects.bulk_create(reviews)
        messages.success(request, f"{len(reviews)} reviews imported.")
        return redirect("review_list")
    context = {"form": form, "heading": "Import reviews from CSV", "button": "Import"}
```

- `**row` fills product, rating and text.
- Nothing is saved if even one row is wrong.

## Expected output

- Importing the sample file says `8 reviews imported.`
- A wrong rating shows an error with the review number
- A photo file is refused

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This field is required` for the file | Add `enctype="multipart/form-data"` to the form tag. |
| The first column is not found | Decode with `utf-8-sig`. Excel adds a hidden mark at the start of the file. |
| A review with a comma breaks the row | Put the text inside double quotes in the CSV file. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do we limit the number of rows?

   <details><summary>Answer</summary>A very large file can slow down the server.</details>

3. What does csv.DictReader give for each line?

   <details><summary>Answer</summary>A dictionary with the column names as keys.</details>

---

Next: [Part 13](../part-13/README.md)
