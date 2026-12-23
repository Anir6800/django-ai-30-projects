from common import *


def code(o):
    search_code(o, ["Q(title__icontains=query)", "| Q(goal__icontains=query)", "| Q(code__icontains=query)"], "Search by title, goal or code",
                [("low", "Below 60"), ("medium", "60 to 99"), ("high", "100 (no problems)")], "level", '''
    if level == "low":
        reports = reports.filter(score__lt=60)
    elif level == "medium":
        reports = reports.filter(score__gte=60, score__lt=100)
    elif level == "high":
        reports = reports.filter(score=100)
''', "Health filter")


LESSON = lesson16("bill", "title, goal and code", "level = request.GET", 7, "Filter by health score", ["`__lt` means less than.", "`__gte` means greater than or equal to."], 13)
code, LESSON = part(code, LESSON)
