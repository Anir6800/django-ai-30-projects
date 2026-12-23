from common import JS_SNIP, L17, charts, dashboard_page
from text import K


def code(o):
    o = K.ops(o)
    V = "movies/views.py"
    o.write("movies/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Sum

from movies.models import MOODS


def dashboard_stats(user):
    watched = user.watchlist.filter(status="watched").select_related("movie")
    totals = watched.aggregate(rating=Avg("rating"), minutes=Sum("movie__minutes"))
    genres = Counter(item.movie.get_genre_display() for item in watched).most_common()
    moods = Counter(mood for pick in user.picks.all() for mood in pick.moods)
    return {
        "watched": watched.count(),
        "hours": round((totals["minutes"] or 0) / 60, 1),
        "average": round(totals["rating"] or 0, 1),
        "waiting": user.watchlist.filter(status="want").count(),
        "genre_chart": {
            "labels": [name for name, _ in genres],
            "values": [total for _, total in genres],
        },
        "mood_chart": {
            "labels": [name for value, name in MOODS if moods[value]],
            "values": [moods[value] for value, name in MOODS if moods[value]],
        },
    }
''')
    o.replace(V, "from .services.make_pick import make_pick\n", "from .services.make_pick import make_pick\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "movies/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.urls("watch_delete", 'path("dashboard/", views.dashboard, name="dashboard")')
    dashboard_page(o, [("Films watched", "{{ stats.watched }}"), ("Hours watched", "{{ stats.hours }}"), ("Average rating", "{{ stats.average }}"), ("Want to watch", "{{ stats.waiting }}")],
        [("genre", "Watched films by genre", "genre_chart", "Bar chart of genres"), ("mood", "Moods you ask for", "mood_chart", "Bar chart of moods")],
        "stats.watched", '''<p>No watched films yet. <a href="{% url 'movie_list' %}">Choose a film and mark it as watched</a>.</p>''')
    charts(o, '''
drawChart("genre-chart", "genre-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Films" } } },
});
drawChart("mood-chart", "mood-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Times chosen" } } },
});
''')
    o.nav("Pick a film", "dashboard", "Dashboard")


LESSON = K.lesson(L17,
    goal="Show the user's film habits with four numbers and two charts.",
    outcomes=["Calculate an average and a sum in the database", "Count films by genre", "Draw charts with Chart.js"],
    analogy="A cricket scoreboard does not show every ball again. It shows runs, overs and wickets in one look. Our dashboard is the scoreboard of your film evenings.",
    code=[("movies/services/stats.py", "watched = user", 4, "Calculate the numbers", ["`Sum` can follow a link: `movie__minutes` reads the film's length.", "`Avg` ignores films without a rating."]),
          ("movies/templates/movies/dashboard.html", "{{ stats.genre_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          JS_SNIP],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Mark 3 films as watched and pick films twice to see good charts."],
    expected=["Four cards show films, hours, average rating and films to watch", "One chart shows your genres", "One chart shows the moods you ask for"],
    task=["Show watched films, hours, average rating and want-to-watch films.", "Draw a bar chart of watched films by genre.", "Draw a bar chart of the moods the user chose.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 watched films and 2 picks", "A new user sees a message, not an error"],
    extra="Add a card with the language that the user watches most.",
    quiz=[("What does Sum do?", "It adds numbers in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("What does movie__minutes mean?", "Follow the link to the film and read its minutes.")])
