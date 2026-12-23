import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, S = "parking/models.py", "parking/views.py", "parking/management/commands/seed_demo.py"
    o.append(M, '''

class HourRecord(models.Model):
    """How full one area was during one hour in the past."""
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name="records")
    date = models.DateField()
    hour = models.PositiveSmallIntegerField()
    percent = models.PositiveSmallIntegerField("percent full")

    class Meta:
        ordering = ["area", "date", "hour"]

    def __str__(self):
        return f"{self.area}, {self.date} {self.hour}:00, {self.percent}%"
''')
    o.migration("hour_record")
    o.write("parking/services/predict.py", '''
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
''')
    o.replace(S, "import Booking, ParkingArea, Slot\n", "import Booking, HourRecord, ParkingArea, Slot\n")
    o.replace(S, '''class Command(BaseCommand):''', '''# For each area: busiest hour and top percent on weekdays, then the same for weekends.
PATTERNS = {
    "City Mall Parking": (18, 80, 17, 98), "Riverside Parking": (18, 60, 18, 95),
    "Old Market Parking": (13, 95, 13, 80), "Station Parking": (9, 95, 11, 70),
    "University Gate Parking": (11, 90, 11, 35), "Lake Garden Parking": (19, 65, 18, 95),
    "Tech Park Parking": (12, 95, 12, 30), "South Bus Stand Parking": (10, 85, 12, 70),
}


def add_past_hours():
    """Made-up past data: 28 days, from 6:00 to 22:00. Real life has surprises, so we add noise."""
    rng = random.Random(28)
    today = timezone.localdate()
    records = []
    for area in ParkingArea.objects.filter(owner=None):
        week_hour, week_top, end_hour, end_top = PATTERNS[area.name]
        for days_ago in range(28, 0, -1):
            date = today - timedelta(days=days_ago)
            peak, top = (end_hour, end_top) if date.weekday() >= 5 else (week_hour, week_top)
            for hour in range(6, 23):
                percent = top - 8 * abs(hour - peak) + rng.randint(-12, 12)
                records.append(HourRecord(area=area, date=date, hour=hour,
                                          percent=min(100, max(2, percent))))
    HourRecord.objects.filter(area__owner=None).delete()
    HourRecord.objects.bulk_create(records)


class Command(BaseCommand):''')
    o.replace(S, '''        add_sample_bookings()
        self''', '''        add_sample_bookings()
        add_past_hours()
        self''')
    o.replace(V, "from .services.nearby import find_areas, results_map\n", "from .services.nearby import find_areas, results_map\nfrom .services.predict import busy_hours\n")
    o.replace(V, "from django.contrib import messages\n", "import calendar\n\nfrom django.contrib import messages\n")
    o.append(V, '''

def area_busy(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    day = request.GET.get("day", "")
    weekday = int(day) if day in list("0123456") else this_hour().weekday()
    return render(request, "parking/area_busy.html", {
        "area": area, "weekday": weekday, "days": list(enumerate(calendar.day_name)),
        "day_name": calendar.day_name[weekday], "busy": busy_hours(area, weekday),
    })
''')
    o.replace("parking/urls.py", '''    path("areas/<int:pk>/book/"''', '''    path("areas/<int:pk>/busy/", views.area_busy, name="area_busy"),
    path("areas/<int:pk>/book/"''')
    o.page("area_busy", "Busy hours", '''
<a href="{% url 'area_detail' area.pk %}">Back to {{ area.name }}</a>
<h1 class="h3 mt-2">Busy hours at {{ area.name }}</h1>
<div class="d-flex flex-wrap gap-2 mb-3">
  {% for number, name in days %}
  <a class="btn btn-sm {% if number == weekday %}btn-brand{% else %}btn-outline-secondary{% endif %}"
     href="?day={{ number }}">{{ name }}</a>
  {% endfor %}
</div>
{% if busy %}
<div class="row g-4">
  <div class="col-lg-7">
    <div class="card card-body">
      <h2 class="h6">Prediction for {{ day_name }} <span class="badge text-bg-light border">{{ busy.method }}</span></h2>
      {% for row in busy.rows %}
      <div class="d-flex align-items-center gap-2 mb-1">
        <span class="busy-hour">{{ row.hour }}:00</span>
        <div class="progress flex-grow-1" role="progressbar" aria-label="{{ row.hour }}:00"
             aria-valuenow="{{ row.percent }}" aria-valuemin="0" aria-valuemax="100">
          <div class="progress-bar level-{{ row.level|lower }}" style="width: {{ row.percent }}%"></div>
        </div>
        <span class="busy-text">{{ row.percent }}% {{ row.level }}</span>
      </div>
      {% endfor %}
    </div>
  </div>
  <div class="col-lg-5">
    <div class="card card-body">
      <h2 class="h6">Which method is better?</h2>
      <table class="table mb-2">
        <thead><tr><th>Method</th><th>Average error</th></tr></thead>
        <tbody>
          {% for name, error in busy.errors.items %}
          <tr {% if name == busy.method %}class="fw-bold"{% endif %}><td>{{ name }}</td><td>{{ error }} points</td></tr>
          {% endfor %}
        </tbody>
      </table>
      <p class="mb-2">Each method learned from the older days and then predicted the last 7 days.
        The app uses the one with the smaller error.</p>
      <p class="small text-secondary mb-0">The past data is made-up sample data. This is a prediction, not a promise.</p>
    </div>
  </div>
</div>
{% else %}
<p>Not enough past data yet. We need at least 14 days.</p>
{% endif %}''')
    o.append("parking/static/parking/style.css", '''
.busy-hour { width: 52px; text-align: right; }
.busy-text { width: 104px; }
.level-quiet { background: #16a34a; }
.level-medium { background: #f59e0b; }
.level-busy { background: #dc2626; }
''')
    o.replace("@T@area_detail.html", '''">Book a slot</a>
''', '''">Book a slot</a>
    <a class="btn btn-outline-secondary btn-sm" href="{% url 'area_busy' area.pk %}">Busy hours</a>
''')
    o.replace("parking/admin.py", "import Booking, ParkingArea, Slot\n", "import Booking, HourRecord, ParkingArea, Slot\n")
    o.append("parking/admin.py", '''

@admin.register(HourRecord)
class HourRecordAdmin(admin.ModelAdmin):
    list_display = ["area", "date", "hour", "percent"]
    list_filter = ["area"]
''')

LESSON = k.t(dict(
    title="Machine learning: predict the busy hours",
    goal="Learn from past data how full a parking area will be, and test which method is better.",
    outcomes=["Predict with a simple average", "Write a small machine learning method (KNN) yourself", "Compare two methods in a fair test"],
    analogy="To guess how busy the canteen is on Monday at 1, you remember similar days and take the middle. KNN does the same with numbers.",
    concepts=[("KNN", "K nearest neighbours. Find the k most similar past examples and take their average."),
              ("Training and test data", "Learn from old days, then test on other days. Never test on the same data."),
              ("Average error", "How far the predictions are from the truth. A smaller number is better.")],
    code=[("parking/services/predict.py", "def difference", 4, "How similar are two hours?", ["One hour earlier or later adds 1.", "A weekday and a weekend day are very different, so we add 3."]),
          ("parking/services/predict.py", "def nearest_neighbours", 4, "The KNN method", ["Sort all past hours by similarity.", "Take the first 9 and calculate their average."]),
          ("parking/services/predict.py", "def compare_methods", 12, "A fair exam", ["The last 7 days are the exam. The methods never see them before.", "The error is the average distance from the true percent."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/areas/1/busy/",
    build=["Create the `HourRecord` model and migrate.", "Add 28 days of made-up past data to `seed_demo.py`.", "Write both methods in `services/predict.py`.", "Write `compare_methods`.", "Show the busy hours with coloured bars.", "This project needs no AI key. Everything runs on your computer."],
    expected=["Each area shows 17 bars, from 6:00 to 22:00", "The badge shows which method made the prediction", "Your own new area shows `Not enough past data yet`"],
    mistakes=[("The error is 0", "You tested on the same data that you learned from."),
              ("`ZeroDivisionError`", "The list of records is empty. Check for enough past data first."),
              ("Sunday looks the same as Monday", "Add the weekend rule to `difference`.")],
    task=["Create a table with past hours and add sample data.", "Predict with the average of the same weekday and hour.", "Predict with the 9 most similar hours.", "Compare both methods on the last 7 days."],
    done=["The page shows the error of both methods", "The app uses the method with the smaller error"],
    extra="Install `scikit-learn` and compare your result with its `KNeighborsRegressor`.",
    quiz=[("What does K mean in KNN?", "The number of similar examples that we use."),
          ("Why do we keep 7 days for the exam?", "A fair test needs data that the method has not seen."),
          ("Predicted 70%, true 80%. What is the error?", "10 points.")]))
