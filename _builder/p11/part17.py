from common import CHART_SCRIPTS, chart_card, chart_js, fill, lesson, nav, number_cards
from text import P, TEXT

T = "captions/templates/captions/"

def code(o):
    V = "captions/views.py"
    o.write("captions/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Count

from captions.models import MOODS, Suggestion


def dashboard_stats(user):
    posts = user.posts.all()
    moods = posts.values("mood").annotate(total=Count("id")).order_by("-total")
    names = dict(MOODS)
    tags = Counter(tag for post in posts for tag in post.hashtags.split())
    top = tags.most_common(6)
    return {
        "posts": posts.count(),
        "ready": posts.exclude(caption="").count(),
        "suggestions": Suggestion.objects.filter(post__owner=user).count(),
        "mood_chart": {
            "labels": [names[row["mood"]] for row in moods],
            "values": [row["total"] for row in moods],
        },
        "tag_chart": {
            "labels": [tag for tag, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "from .services.suggestions import", "from .services.stats import dashboard_stats\nfrom .services.suggestions import")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "captions/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("captions/urls.py", '''    path("history/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", ''')
    o.write(T + "dashboard.html", '''
{% extends "captions/base.html" %}
{% load static %}

{% block title %}Dashboard | Caption Maker{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
''' + number_cards([("My posts", "{{ stats.posts }}"), ("Posts with a caption", "{{ stats.ready }}"), ("Sets of suggestions", "{{ stats.suggestions }}")]).replace("col-6 col-md-4", "col-md-4") + '''
{% if stats.posts %}
<div class="row g-3">
''' + chart_card("Hashtags you use most", "tag-chart", "Bar chart of hashtags")
    + chart_card("Posts by mood", "mood-chart", "Bar chart of moods") + '''</div>
{{ stats.tag_chart|json_script:"tag-data" }}
{{ stats.mood_chart|json_script:"mood-data" }}
{% else %}
<p>No posts yet. <a href="{% url 'post_create' %}">Make your first post</a>.</p>
{% endif %}
{% endblock %}
''' + fill(CHART_SCRIPTS, P))
    chart_js(o, P, TEXT["color"], '''const posts = { ticks: { precision: 0 }, title: { display: true, text: "Posts" } };
drawChart("tag-chart", "tag-data", "bar", { indexAxis: "y", scales: { x: posts } });
drawChart("mood-chart", "mood-data", "bar", { scales: { y: posts } });
''')
    nav(o, P, "Dashboard", "dashboard")

LESSON = lesson(
    title="Dashboard and charts",
    goal="Show the user's posts, moods and favourite hashtags with three numbers and two charts.",
    outcomes=["Count words with Counter", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Counter", "A Python tool that counts how often each item appears."),
              ("annotate", "Adds a calculated value to each group, such as the number of posts per mood."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("captions/services/stats.py", "    posts = user", 5, "Count moods and hashtags", ["`annotate` counts the posts of each mood in the database.", "`split()` cuts the hashtag text into single tags.", "`Counter` counts them."]),
          ("captions/templates/captions/dashboard.html", "{{ stats.tag_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("captions/static/captions/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "The box around the canvas has a fixed height."])],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make 3 or more posts to see good charts."],
    expected=["Three cards show posts, posts with a caption and suggestions", "One chart shows your most used hashtags", "The other chart shows your moods"],
    mistakes=[("Charts are empty", "Make some posts with hashtags first. Sample posts are not counted."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of posts and suggestions.", "Draw a bar chart of the most used hashtags.", "Draw a bar chart of the moods.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 posts", "A new user sees a message, not an error"],
    extra="Add a chart that shows which photo colours you use most.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why does the dashboard not show the sample posts?", "It starts from user.posts, so it counts only your own posts.")])
