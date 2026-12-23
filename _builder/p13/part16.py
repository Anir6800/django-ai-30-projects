from common import *


def code(o):
    search_code(o, ["Q(note__icontains=query) | Q(category__icontains=query)"], "Search by note or category",
                [("over", "Over budget"), ("ok", "No limit crossed")], "budget", '''
    if budget in ("over", "ok"):
        reports = reports.filter(data__over_budget=(budget == "over"))
''', "Budget filter", per_page=10)


LESSON = lesson16("bus", "note and category", "budget = request.GET", 6, "Filter inside JSON data", ["`data__over_budget` looks inside the saved JSON.", "Any other value in the address is ignored."], 11,
    build=["Read `q` from `request.GET` in `expense_list`.", "Filter with `Q` objects.", "Use `Paginator` with 10 expenses per page.", "Create `_pagination.html`.", "Add a budget filter to the history page."],
    expected=["Searching `bus` shows only the bus passes", "After the sample import, `/expenses/` has 4 pages", "The search word stays when you change the page"],
    task=["Add a search box to the expenses page.", "Search in note and category.", "Show 10 expenses on each page.", "Add a filter to the history page."],
    extra="Add a dropdown that shows only one category.")
code, LESSON = part(code, LESSON)
