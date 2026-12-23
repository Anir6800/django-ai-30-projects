from common import JS_SNIP, L17, charts, dashboard_page
from text import K


def code(o):
    o = K.ops(o)
    V = "books/views.py"
    o.write("books/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    finished = user.readings.filter(status="finished").select_related("book")
    average = finished.aggregate(value=Avg("rating"))["value"] or 0
    genres = Counter(reading.book.get_genre_display() for reading in finished).most_common()
    ratings = Counter(reading.rating for reading in finished if reading.rating)
    return {
        "finished": finished.count(),
        "average": round(average, 1),
        "waiting": user.readings.filter(status="want").count(),
        "genre_chart": {
            "labels": [name for name, _ in genres],
            "values": [total for _, total in genres],
        },
        "rating_chart": {
            "labels": [f"{stars} stars" for stars in range(1, 6)],
            "values": [ratings[stars] for stars in range(1, 6)],
        },
    }
''')
    o.replace(V, "from .services.suggest import make_suggestion\n", "from .services.stats import dashboard_stats\nfrom .services.suggest import make_suggestion\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "books/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.urls("reading_delete", 'path("dashboard/", views.dashboard, name="dashboard")')
    dashboard_page(o, [("Books finished", "{{ stats.finished }}"), ("Average rating", "{{ stats.average }}"), ("Want to read", "{{ stats.waiting }}")],
        [("genre", "Finished books by genre", "genre_chart", "Bar chart of genres"), ("rating", "How you rate books", "rating_chart", "Bar chart of ratings")],
        "stats.finished", '''<p>No finished books yet. <a href="{% url 'book_list' %}">Choose a book and rate it</a>.</p>''')
    charts(o, '''
drawChart("genre-chart", "genre-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Books" } } },
});
drawChart("rating-chart", "rating-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Books" } } },
});
''')
    o.nav("Suggest", "dashboard", "Dashboard")


LESSON = K.lesson(L17,
    goal="Show the reader's habits with three numbers and two charts.",
    outcomes=["Calculate an average in the database", "Count books by genre", "Draw charts with Chart.js"],
    analogy="At the end of the year you look at your report card. You do not read every answer sheet again. One page tells you where you are strong.",
    code=[("books/services/stats.py", "finished = user", 4, "Calculate the numbers", ["`aggregate` does the maths in the database. Books without a rating are ignored.", "`Counter` counts the books of each genre."]),
          ("books/templates/books/dashboard.html", "{{ stats.genre_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          JS_SNIP],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Rate 3 or more books to see good charts."],
    expected=["Three cards show finished books, average rating and books to read", "One chart shows your genres", "One chart shows how many stars you give"],
    task=["Show finished books, average rating and want-to-read books.", "Draw a bar chart of finished books by genre.", "Draw a bar chart of the ratings.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 finished books", "A new user sees a message, not an error"],
    extra="Add a yearly reading goal with a progress bar.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why do we show all five star values, even with 0 books?", "So the chart always has the same shape and is easy to compare.")])
