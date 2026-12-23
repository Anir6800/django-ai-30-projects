from common import *

SAMPLE = '''
product,rating,text
KitchenPal Kettle,4,"Boils one litre in about four minutes. The handle stays cool, but the lid is a bit tight."
KitchenPal Kettle,5,"Super super super product! Buy now, limited offer! 100% satisfaction guaranteed!!!!"
KitchenPal Kettle,2,"It stopped heating after ten days. The service centre replaced it, but it took three weeks."
StepLite Shoes,5,"I am so happy with my order. Best quality, best price, best seller. Highly recommended to everyone."
StepLite Shoes,5,"I am so happy with my order. Best quality, best price, best seller. Highly recommended for everyone."
StepLite Shoes,3,"Comfortable for walking to college. The size runs small, so order one number bigger."
StepLite Shoes,1,"Fake fake fake. DO NOT BUY THIS EVER!!!!"
NoteMate Planner,4,"Paper is thick and pen marks do not show on the back. I wish it had more pages for notes."
'''


def code(o):
    o.write("reviews/services/__init__.py", "")
    o.write("reviews/services/csv_reader.py", '''
"""Reads reviews from an uploaded CSV file and checks every row."""
import csv
import io

COLUMNS = {"product", "rating", "text"}
MAX_ROWS = 200


class CsvError(Exception):
    """A problem we can explain to the user."""


def read_reviews(uploaded_file):
    try:
        content = uploaded_file.read().decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise CsvError("Save the file as CSV UTF-8 and try again.") from error

    try:
        reader = csv.DictReader(io.StringIO(content))
        if not COLUMNS.issubset(reader.fieldnames or []):
            raise CsvError("The first line must have the columns: product, rating, text.")
        rows = list(reader)
    except csv.Error as error:
        raise CsvError("This is not a valid CSV file.") from error
    if not rows:
        raise CsvError("The file has no reviews.")
    if len(rows) > MAX_ROWS:
        raise CsvError(f"Please import {MAX_ROWS} reviews or less at one time.")
    return [check_row(number, row) for number, row in enumerate(rows, start=1)]


def check_row(number, row):
    product = (row["product"] or "").strip()
    text = (row["text"] or "").strip()
    rating = (row["rating"] or "").strip()
    if not product or len(product) > 120:
        raise CsvError(f"Review {number}: the product name is missing or too long.")
    if rating not in {"1", "2", "3", "4", "5"}:
        raise CsvError(f"Review {number}: the rating must be 1, 2, 3, 4 or 5.")
    if not 10 <= len(text) <= 5000 or "\\x00" in text:
        raise CsvError(f"Review {number}: the text must have 10 to 5000 characters.")
    return {"product": product, "rating": int(rating), "text": text}
''')
    o.replace(F, "import Review\n", "import Review\nfrom .services.csv_reader import CsvError, read_reviews\n\nMAX_UPLOAD_SIZE = 1024 * 1024  # 1 MB\n")
    o.append(F, '''

class ImportForm(BootstrapMixin, forms.Form):
    file = forms.FileField(
        label="CSV file", help_text="Columns: product, rating, text. Up to 200 reviews and 1 MB.")

    def clean_file(self):
        file = self.cleaned_data["file"]
        if not file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please choose a CSV file.")
        if file.size > MAX_UPLOAD_SIZE:
            raise forms.ValidationError("The file is bigger than 1 MB.")
        try:
            self.rows = read_reviews(file)
        except CsvError as error:
            raise forms.ValidationError(str(error))
        return file
''')
    o.replace(V, "import ReviewForm, SignUpForm\n", "import ImportForm, ReviewForm, SignUpForm\n")
    o.append(V, '''

@login_required
def review_import(request):
    form = ImportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        reviews = [Review(owner=request.user, **row) for row in form.rows]
        Review.objects.bulk_create(reviews)
        messages.success(request, f"{len(reviews)} reviews imported.")
        return redirect("review_list")
    context = {"form": form, "heading": "Import reviews from CSV", "button": "Import"}
    return render(request, "reviews/form.html", context)
''')
    o.replace(U, '''    path("reviews/<int:pk>/", ''', '''    path("reviews/import/", views.review_import, name="review_import"),
    path("reviews/<int:pk>/", ''')
    o.replace(T + "review_list.html", '''  <a class="btn btn-brand" href="{% url 'review_create' %}">Add review</a>
''', '''  <div>
    <a class="btn btn-outline-secondary" href="{% url 'review_import' %}">Import CSV</a>
    <a class="btn btn-brand" href="{% url 'review_create' %}">Add review</a>
  </div>
''')
    o.write("samples/sample_reviews.csv", SAMPLE)


LESSON = dict(
    title="Import reviews from a CSV file",
    goal="Upload a CSV file, check every row and save many reviews in one step.",
    outcomes=["Accept a file upload", "Read a CSV file with Python", "Save many rows with bulk_create"],
    analogy="Importing is like a train ticket checker. One checker walks through the full coach and looks at every ticket. If one ticket is wrong, the checker tells you the exact seat number.",
    concepts=[("CSV file", "A simple table saved as text. Excel and Google Sheets can both make one."),
              ("request.FILES", "Uploaded files arrive here, not in request.POST."),
              ("bulk_create", "Saves many rows with one database query.")],
    code=[("reviews/services/csv_reader.py", "reader = csv.DictReader", 4, "Read the table", ["`DictReader` turns every line into a dictionary.", "The first line must contain our three column names."]),
          ("reviews/services/csv_reader.py", "def check_row", 11, "Check every row", ["The error tells the user which review is wrong.", "Never trust a file, even if your own app made it."]),
          (V, "def review_import", 8, "Save all rows", ["`**row` fills product, rating and text.", "Nothing is saved if even one row is wrong."])],
    run=RUN, open=URL + "reviews/import/",
    build=["Create `reviews/services/` with an empty `__init__.py`.", "Write `services/csv_reader.py`.", "Create `ImportForm` with size and type checks.", "Write the `review_import` view and URL.", "Add an Import CSV button.", "Test with `samples/sample_reviews.csv`."],
    expected=["Importing the sample file says `8 reviews imported.`", "A wrong rating shows an error with the review number", "A photo file is refused"],
    mistakes=[("`This field is required` for the file", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("The first column is not found", "Decode with `utf-8-sig`. Excel adds a hidden mark at the start of the file."),
              ("A review with a comma breaks the row", "Put the text inside double quotes in the CSV file.")],
    task=["Create a form that accepts only CSV files up to 1 MB.", "Check the column names and every rating.", "Save all rows for the logged-in user.", "Show how many reviews were imported."],
    done=["The 8 sample reviews appear in your list", "A file without a rating column is refused"],
    extra="Add an Export CSV button that downloads your own reviews.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we limit the number of rows?", "A very large file can slow down the server."),
          ("What does csv.DictReader give for each line?", "A dictionary with the column names as keys.")])
code, LESSON = part(code, LESSON)
