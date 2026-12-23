"""Predicts how full a parking area will be, using its past hours.

Two methods are compared: a simple average and a small machine learning method (KNN).
"""
AVERAGE, KNN = "Simple average", "Machine learning (KNN)"
EXAM_DAYS = 7


def mean(numbers):
    return sum(numbers) / len(numbers)


def simple_average(records, weekday, hour):
    """The average of the same hour on the same weekday."""
    same = [r.percent for r in records if r.date.weekday() == weekday and r.hour == hour]
    return mean(same or [r.percent for r in records])


def difference(record, weekday, hour):
    """0 means the same kind of hour. A bigger number means less similar."""
    is_weekend, was_weekend = weekday >= 5, record.date.weekday() >= 5
    return abs(record.hour - hour) + (3 if is_weekend != was_weekend else 0)


def nearest_neighbours(records, weekday, hour, k=9):
    """KNN: the average of the k most similar hours."""
    similar = sorted(records, key=lambda record: difference(record, weekday, hour))
    return mean([record.percent for record in similar[:k]])


METHODS = {AVERAGE: simple_average, KNN: nearest_neighbours}


def compare_methods(records):
    """An exam: learn from the older days, predict the last 7 days, measure the error."""
    days = sorted({record.date for record in records})
    exam_days = set(days[-EXAM_DAYS:])
    lessons = [record for record in records if record.date not in exam_days]
    exam = [record for record in records if record.date in exam_days]
    return {
        name: round(mean([
            abs(method(lessons, r.date.weekday(), r.hour) - r.percent) for r in exam
        ]), 1)
        for name, method in METHODS.items()
    }


def level(percent):
    if percent >= 75:
        return "Busy"
    return "Medium" if percent >= 45 else "Quiet"


def busy_hours(area, weekday):
    """The prediction for one weekday, made by the method with the smaller error."""
    records = list(area.records.all())
    if len({record.date for record in records}) < 2 * EXAM_DAYS:
        return None  # not enough past data
    errors = compare_methods(records)
    best = min(errors, key=errors.get)
    rows = []
    for hour in sorted({record.hour for record in records}):
        percent = round(METHODS[best](records, weekday, hour))
        rows.append({"hour": hour, "percent": percent, "level": level(percent)})
    return {"method": best, "errors": errors, "rows": rows}
