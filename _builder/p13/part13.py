from common import *


def code(o):
    o.append(M, '''

class Budget(models.Model):
    """The most money a user wants to spend on one category in a month."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets"
    )
    category = models.CharField(max_length=10, choices=CATEGORIES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "category"], name="one_budget_per_category")
        ]

    def __str__(self):
        return f"{self.get_category_display()}: Rs. {self.amount}"
''')
    o.run("manage.py", "makemigrations", APP, "-n", "budget")
    o.write("expenses/services/insights.py", '''
"""Compares one month with the month before, with the budgets and with usual prices."""
from collections import defaultdict
from datetime import timedelta

from expenses.models import CATEGORIES

UNUSUAL_TIMES = 2  # unusual means more than 2 times the usual amount
MIN_OTHERS = 3  # we need at least 3 other expenses to know what is usual


def month_insights(user, month):
    """month is the first day of a month. Returns simple values that can be saved as JSON."""
    expenses = list(user.expenses.all())
    last_month = (month - timedelta(days=1)).replace(day=1)
    now, before = totals(expenses, month), totals(expenses, last_month)
    budgets = {budget.category: budget.amount for budget in user.budgets.all()}
    total, previous = sum(now.values()), sum(before.values())
    categories = [
        category_row(name, now[code], before[code], budgets.get(code))
        for code, name in CATEGORIES if now[code] or before[code]
    ]
    return {
        "month": f"{month:%Y-%m}",
        "label": f"{month:%B %Y}",
        "total": float(total),
        "previous": float(previous),
        "change": percent(total - previous, previous),
        "categories": sorted(categories, key=lambda row: -row["total"]),
        "over_budget": any(row["over"] for row in categories),
        "unusual": find_unusual(expenses, month),
    }


def totals(expenses, month):
    """Money spent in one month for each category."""
    result = defaultdict(int)
    for expense in expenses:
        if (expense.date.year, expense.date.month) == (month.year, month.month):
            result[expense.category] += expense.amount
    return result


def percent(part, whole):
    return round(part / whole * 100) if whole else None


def category_row(name, total, previous, budget):
    return {
        "name": name, "total": float(total), "previous": float(previous),
        "difference": float(total - previous),
        "budget": float(budget) if budget else None,
        "used": percent(total, budget) if budget else None,
        "over": bool(budget) and total > budget,
    }


def find_unusual(expenses, month):
    groups = defaultdict(list)
    for expense in expenses:
        groups[expense.category].append(expense)
    found = []
    for group in groups.values():
        whole = sum(expense.amount for expense in group)
        for expense in group:
            others = len(group) - 1
            if others < MIN_OTHERS or expense.date.replace(day=1) != month:
                continue
            usual = (whole - expense.amount) / others
            if expense.amount > UNUSUAL_TIMES * usual:
                found.append({
                    "note": expense.note, "category": expense.get_category_display(),
                    "amount": float(expense.amount), "usual": round(float(usual)),
                })
    return found
''')
    o.replace(F, "from django import forms\n", "from datetime import date\n\nfrom django import forms\n")
    o.replace(F, "import MAX_AMOUNT, Expense\n", "import CATEGORIES, MAX_AMOUNT, Expense\n")
    o.append(F, '''

class MonthForm(BootstrapMixin, forms.Form):
    """Shows only months in which the user has expenses."""
    month = forms.ChoiceField()

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        months = user.expenses.dates("date", "month", order="DESC")
        self.fields["month"].choices = [(f"{m:%Y-%m}", f"{m:%B %Y}") for m in months]

    def clean_month(self):
        return date.fromisoformat(self.cleaned_data["month"] + "-01")


class BudgetForm(BootstrapMixin, forms.Form):
    """One field for each category. An empty field means no budget."""

    def __init__(self, *args, user, **kwargs):
        self.user = user
        saved = {budget.category: budget.amount for budget in user.budgets.all()}
        super().__init__(*args, initial=saved, **kwargs)
        for code, name in CATEGORIES:
            self.fields[code] = forms.DecimalField(
                label=f"{name} (rupees in a month)", required=False,
                min_value=1, max_value=MAX_AMOUNT, decimal_places=2,
            )
            self.fields[code].widget.attrs["class"] = "form-control"

    def save(self):
        for code, amount in self.cleaned_data.items():
            if amount:
                self.user.budgets.update_or_create(category=code, defaults={"amount": amount})
            else:
                self.user.budgets.filter(category=code).delete()
''')
    o.replace(V, "import CsvForm, ExpenseForm, SignUpForm\n", "import BudgetForm, CsvForm, ExpenseForm, MonthForm, SignUpForm\n")
    o.replace(V, "import read_csv, save_rows\n", "import read_csv, save_rows\nfrom .services.insights import month_insights\n")
    o.append(V, '''

@login_required
def budgets(request):
    form = BudgetForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budgets saved.")
        return redirect("insights")
    context = {"form": form, "heading": "My monthly budgets"}
    return render(request, "expenses/form.html", context)


@login_required
def insights(request):
    form = MonthForm(request.GET or None, user=request.user)
    context = {"form": form}
    if form.is_valid():
        context["result"] = {"data": month_insights(request.user, form.cleaned_data["month"])}
    return render(request, "expenses/insights.html", context)
''')
    o.replace(U, "]\n", '''    path("budgets/", views.budgets, name="budgets"),
    path("insights/", views.insights, name="insights"),
]
''')
    o.write(T + "insights.html", page("Insights", '''
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Insights</h1>
    <form method="get" class="card card-body">
      {% include "expenses/_fields.html" %}
      <button class="btn btn-brand" type="submit">Show insights</button>
    </form>
    <p class="mt-3"><a href="{% url 'budgets' %}">Change my budgets</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      <h2 class="h4">{{ result.data.label }}</h2>
      {% include "expenses/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a month. If the list is empty,
        <a href="{% url 'import_csv' %}">import your expenses</a> first.</p>
    {% endif %}
  </div>
</div>'''))
    o.write(T + "_result.html", '''
{% with data=result.data %}
<div class="card card-body mb-3">
  <p class="mb-0">You spent <strong class="fs-4">Rs. {{ data.total|floatformat:"0g" }}</strong>
    {% if data.change is None %}
      <span class="text-secondary">There is no month before to compare.</span>
    {% else %}
      <span class="badge {% if data.change > 0 %}text-bg-danger{% else %}text-bg-success{% endif %}">
        {% if data.change > 0 %}+{% endif %}{{ data.change }}%</span>
      <span class="text-secondary">Last month: Rs. {{ data.previous|floatformat:"0g" }}</span>
    {% endif %}
  </p>
</div>

{% for item in data.unusual %}
<div class="alert alert-warning">
  <strong>Unusual: {{ item.note }}</strong> cost Rs. {{ item.amount|floatformat:"0g" }}.
  Your other expenses in {{ item.category }} are about Rs. {{ item.usual|floatformat:"0g" }}.
</div>
{% endfor %}

<div class="card card-body mb-3">
  <h2 class="h6">Each category</h2>
  <div class="table-responsive">
    <table class="table align-middle mb-0">
      <thead><tr><th>Category</th><th>Spent</th><th>Change</th><th class="w-50">Budget</th></tr></thead>
      <tbody>
        {% for row in data.categories %}
        <tr>
          <td>{{ row.name }}</td>
          <td>{{ row.total|floatformat:"0g" }}</td>
          <td>{% if row.difference > 0 %}+{% endif %}{{ row.difference|floatformat:"0g" }}</td>
          <td>
            {% if row.budget %}
            <div class="progress" role="progressbar" aria-label="{{ row.name }} budget used"
                 aria-valuenow="{{ row.used }}" aria-valuemin="0" aria-valuemax="100">
              <div class="progress-bar {% if row.over %}bg-danger{% else %}bg-success{% endif %}"
                   style="width: {{ row.used }}%"></div>
            </div>
            <small>{{ row.used }}% of Rs. {{ row.budget|floatformat:"0g" }}
              {% if row.over %}<strong class="text-danger">Over budget</strong>{% endif %}</small>
            {% else %}<small class="text-secondary">No budget</small>{% endif %}
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
</div>
{% endwith %}
''')
    nav(o, "Import", "insights", "Insights")


LESSON = dict(
    title="Main logic: compare months and find unusual spending",
    goal="Compare a month with the month before, check the budgets and find unusual expenses.",
    outcomes=["Add up money for each category", "Calculate a change in percent", "Find a value that is far from the usual"],
    analogy="Your mother knows the usual price of vegetables. If one bill is two times higher, she notices it at once. We teach the computer the same habit.",
    concepts=[("Budget", "The most money you want to spend on one category in a month."),
              ("Percent change", "`(new - old) / old * 100`. From 100 to 150 is +50%."),
              ("Unusual", "More than 2 times the average of your other expenses in that category.")],
    code=[("expenses/services/insights.py", "def totals", 7, "Money for each category", ["`defaultdict(int)` starts every category at 0.", "Only expenses of the chosen month are added."]),
          ("expenses/services/insights.py", "def percent", 2, "Percent, but never divide by zero", ["The first month has no month before.", "Then we return `None` and the page says so."]),
          ("expenses/services/insights.py", "            others = len", 9, "Find unusual expenses", ["The expense is compared with the average of all others.", "With fewer than 3 others we stay silent, because we do not know what is usual."])],
    run=RUN, open=URL + "insights/",
    build=["Create the `Budget` model and migrate.", "Write `services/insights.py`.", "Create `MonthForm` and `BudgetForm`.", "Write the `budgets` and `insights` views.", "Create `insights.html` and `_result.html`.", "Set a food budget of 2500 and look at November 2026."],
    expected=["November is 41% higher than October", "`Winter jacket` is shown as unusual", "Food is over the budget of 2500"],
    mistakes=[("`ZeroDivisionError`", "Check that the old total is not 0 before you divide."),
              ("The month list is empty", "Import `samples/expenses.csv` with this account first."),
              ("`Object of type Decimal is not JSON serializable`", "Change money to `float` only at the end, when the calculation is finished.")],
    task=["Add up the expenses of one month for each category.", "Show the change from last month in percent.", "Let the user set a budget for each category.", "Mark expenses that are more than 2 times the usual amount."],
    done=["The first month shows no percent and no error", "Food turns red when it is over the budget"],
    extra="Show how much money is left in each budget.",
    quiz=[("What is the change from 200 to 250 in percent?", "+25%."),
          ("Why do we need 3 other expenses?", "With one or two we cannot know what is usual."),
          ("Is unusual spending always bad?", "No. A jacket for winter can be a good reason. The app only shows it.")])
code, LESSON = part(code, LESSON)
