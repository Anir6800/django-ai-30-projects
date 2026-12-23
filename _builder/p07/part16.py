from common import *


def code(o):
    search_code(o, ["Q(product__icontains=query) | Q(text__icontains=query)"], "Search by product or text",
                [("low", "Few signs (0 to 29)"), ("medium", "Some signs (30 to 59)"), ("high", "Many signs (60 and above)")], "level", '''
    if level == "low":
        checks = checks.filter(score__lt=30)
    elif level == "medium":
        checks = checks.filter(score__gte=30, score__lt=60)
    elif level == "high":
        checks = checks.filter(score__gte=60)
''', "Score filter")


LESSON = lesson16("lamp", "product and review text", "level = request.GET", 7, "Filter by score", ["`__lt` means less than.", "`__gte` means greater than or equal to."], 11)
code, LESSON = part(code, LESSON)
