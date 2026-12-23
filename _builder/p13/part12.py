from common import *

CSV = '''
date,category,note,amount
2026-08-02,rent,Hostel rent,4500
2026-08-03,travel,Bus pass,450
2026-08-05,food,Groceries,820
2026-08-12,food,Canteen lunch,640
2026-08-16,study,Python book,550
2026-08-21,shopping,T-shirt,450
2026-08-25,fun,Movie ticket,250
2026-08-28,bills,Phone recharge,299
2026-09-01,rent,Hostel rent,4500
2026-09-02,travel,Bus pass,450
2026-09-06,food,Groceries,900
2026-09-14,food,Canteen lunch,700
2026-09-18,shopping,Laptop bag,600
2026-09-20,study,Printing,240
2026-09-26,fun,Cricket match,300
2026-09-28,bills,Phone recharge,299
01/10/2026,rent,Hostel rent,"4,500"
02/10/2026,travel,Bus pass,450
05/10/2026,food,Groceries,950
11/10/2026,food,Canteen lunch,720
15/10/2026,health,Medicine,320
20/10/2026,shopping,Festival gift,380
24/10/2026,fun,Movie ticket,250
28/10/2026,bills,Phone recharge,299
30/10/2026,study,Exam form,400
2026-11-01,rent,Hostel rent,4500
2026-11-02,travel,Bus pass,450
2026-11-04,food,Groceries,1150
2026-11-10,food,Canteen lunch,980
2026-11-14,food,Birthday treat,900
2026-11-16,shopping,Winter jacket,2800
2026-11-21,study,Project printing,260
2026-11-25,fun,Movie ticket,300
2026-11-28,bills,Phone recharge,299
'''


def code(o):
    o.write("samples/expenses.csv", CSV)
    o.write("expenses/services/__init__.py", "")
    o.write("expenses/services/csv_import.py", '''
"""Reads expenses from a CSV file. Good rows are used, bad rows are reported."""
import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation

from expenses.models import CATEGORIES, MAX_AMOUNT, Expense

MAX_ROWS = 500
COLUMNS = {"date", "category", "note", "amount"}


def read_csv(data):
    """Returns (rows, problems). Raises ValueError when the whole file is wrong."""
    try:
        text = data.decode("utf-8-sig")  # -sig removes a hidden mark that Excel adds
        reader = csv.DictReader(io.StringIO(text))
        lines = [(reader.line_num, line) for line in reader]
    except (UnicodeDecodeError, csv.Error):
        raise ValueError("Please save the file as CSV UTF-8.")
    if not COLUMNS <= set(reader.fieldnames or []):
        raise ValueError("The first line must be: date,category,note,amount")
    if len(lines) > MAX_ROWS:
        raise ValueError(f"Please import at most {MAX_ROWS} rows.")
    rows, problems = [], []
    for number, line in lines:
        try:
            rows.append(read_row(line))
        except ValueError as error:
            problems.append(f"Line {number}: {error}")
    return rows, problems


def read_row(line):
    category = (line["category"] or "").strip().lower()
    note = (line["note"] or "").strip()[:100]
    return {
        "date": read_date((line["date"] or "").strip()),
        "category": category if category in dict(CATEGORIES) else "other",
        "note": note or "No note",
        "amount": read_amount(line["amount"] or ""),
    }


def read_date(text):
    for pattern in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    raise ValueError("the date is not correct")


def read_amount(text):
    try:
        amount = Decimal(text.replace(",", "").strip())
    except InvalidOperation:
        raise ValueError("the amount is not a number")
    if not amount.is_finite() or not Decimal("0.01") <= amount <= MAX_AMOUNT:
        raise ValueError("the amount is too small or too big")
    return round(amount, 2)


def save_rows(user, rows):
    """Saves only new rows, so a file can be imported twice. Returns the number."""
    old = set(user.expenses.values_list("date", "note", "amount"))
    new = [row for row in rows if (row["date"], row["note"], row["amount"]) not in old]
    Expense.objects.bulk_create([Expense(owner=user, **row) for row in new])
    return len(new)
''')
    o.append(F, '''

class CsvForm(BootstrapMixin, forms.Form):
    file = forms.FileField(
        label="CSV file", help_text="Columns: date, category, note, amount. At most 1 MB."
    )

    def clean_file(self):
        file = self.cleaned_data["file"]
        if not file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please choose a .csv file.")
        if file.size > 1024 * 1024:
            raise forms.ValidationError("The file is too big. The limit is 1 MB.")
        return file
''')
    o.replace(V, "import ExpenseForm, SignUpForm\nfrom .models import Expense\n", "import CsvForm, ExpenseForm, SignUpForm\nfrom .models import Expense\nfrom .services.csv_import import read_csv, save_rows\n")
    o.append(V, '''

@login_required
def import_csv(request):
    form = CsvForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            rows, problems = read_csv(form.cleaned_data["file"].read())
        except ValueError as error:
            form.add_error("file", str(error))
        else:
            saved = save_rows(request.user, rows)
            messages.success(request, f"{saved} new expenses, {len(rows) - saved} already saved.")
            for problem in problems[:5]:
                messages.warning(request, problem)
            return redirect("expense_list")
    context = {"form": form, "heading": "Import expenses", "button": "Import"}
    return render(request, "expenses/form.html", context)
''')
    o.replace(U, "]\n", '''    path("import/", views.import_csv, name="import_csv"),
]
''')
    first_private_nav(o, "import_csv", "Import")


LESSON = dict(
    title="Import expenses from a CSV file",
    goal="Let users import many expenses at once and tell them which lines are wrong.",
    outcomes=["Upload and check a file", "Read a CSV file with Python", "Report mistakes with line numbers"],
    analogy="A teacher gets a list of names on paper. She copies the clear names into the register and puts a red mark beside the lines she cannot read. Our import does the same.",
    concepts=[("CSV", "A simple table in a text file. Commas separate the columns. Excel can save it."),
              ("DictReader", "A Python tool that gives each line as a dictionary with column names."),
              ("bulk_create", "Saves many rows with one database query, so it is fast.")],
    code=[("expenses/services/csv_import.py", "    rows, problems = [], []", 7, "Good rows and bad rows", ["`number` is the line in the file, so the user finds the mistake quickly.", "One bad line does not stop the other lines."]),
          ("expenses/services/csv_import.py", "def read_date", 7, "Two ways to write a date", ["We try the first pattern and then the second.", "If both fail, the line is reported."]),
          ("expenses/services/csv_import.py", "def save_rows", 6, "No duplicates", ["`old` has all saved expenses of this user.", "Only new rows are saved."])],
    run=RUN, open=URL + "import/",
    build=["Write `services/csv_import.py`.", "Create `CsvForm` and check the file name and size.", "Write the `import_csv` view and its URL.", "Import `samples/expenses.csv`.", "Import the same file again and read the message."],
    expected=["The first import says `34 new expenses, 0 already saved`", "The second import says `0 new expenses, 34 already saved`", "A wrong line shows a yellow message with its line number"],
    mistakes=[("The file is always empty", "The form needs `enctype=\"multipart/form-data\"` and the view needs `request.FILES`."),
              ("`Please save the file as CSV UTF-8`", "In Excel, choose Save As and then CSV UTF-8."),
              ("A new expense is skipped as already saved", "The date, note and amount are the same as an old one. Change the note, for example Evening tea.")],
    task=["Make a form that accepts only CSV files under 1 MB.", "Read date, category, note and amount from each line.", "Show the line number of every wrong line.", "Do not save the same expense twice."],
    done=["The sample file adds 34 expenses", "A file with one wrong line still imports the other lines"],
    extra="Add a button that downloads all expenses as a CSV file.",
    quiz=[("Why do we check the file on the server?", "A user can send any file, even if the browser shows only CSV files."),
          ("Why do we use Decimal for the amount?", "It keeps money exact."),
          ("What happens to an unknown category?", "It becomes Other, so the expense is not lost.")])
code, LESSON = part(code, LESSON)
