from common import CHART_SCRIPTS, chart_card, chart_js, fill, lesson, nav, number_cards
from text import P, TEXT

T = "market/templates/market/"

def code(o):
    V = "market/views.py"
    o.write("market/services/stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Avg, Count, Sum

from market.models import Offer, Product


def dashboard_stats(user):
    mine = user.products.all()
    my_offers = Offer.objects.for_user(user)
    paid = my_offers.filter(product__owner=user, status="paid")
    answer = [offer for offer in my_offers.filter(status="open").select_related("product__owner")
              if offer.next_person() == user]
    statuses = my_offers.values("status").annotate(total=Count("id")).order_by("status")
    names = dict(Offer.STATUSES)
    prices = Product.objects.exclude(status="sold").values("category__name")
    prices = prices.annotate(average=Avg("price")).order_by("-average")
    return {
        "for_sale": mine.exclude(status="sold").count(),
        "sold": mine.filter(status="sold").count(),
        "earned": paid.aggregate(total=Sum("amount"))["total"] or 0,
        "to_answer": len(answer),
        "offer_chart": {
            "labels": [names[row["status"]] for row in statuses],
            "values": [row["total"] for row in statuses],
        },
        "price_chart": {
            "labels": [row["category__name"] for row in prices],
            "values": [round(row["average"]) for row in prices],
        },
    }
''')
    o.replace(V, "import fair_price\n", "import fair_price\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "market/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("market/urls.py", '''    path("compare/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("compare/", ''')
    o.write(T + "dashboard.html", '''
{% extends "market/base.html" %}
{% load static humanize %}

{% block title %}Dashboard | Campus Bazaar{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
''' + number_cards([("Products for sale", "{{ stats.for_sale }}"), ("Offers to answer", "{{ stats.to_answer }}"), ("Products sold", "{{ stats.sold }}"), ("Sold for (practice)", "Rs {{ stats.earned|intcomma }}")]) + '''
<div class="row g-3">
''' + chart_card("My offers by status", "offer-chart", "Bar chart of offers")
    + chart_card("Average price of products for sale", "price-chart", "Bar chart of average prices") + '''</div>
{% if not stats.offer_chart.labels %}
<p class="mt-3">You have no offers yet. <a href="{% url 'product_list' %}">Browse products</a>.</p>
{% endif %}
{{ stats.offer_chart|json_script:"offer-data" }}
{{ stats.price_chart|json_script:"price-data" }}
{% endblock %}
''' + fill(CHART_SCRIPTS, P))
    chart_js(o, P, TEXT["color"], '''drawChart("offer-chart", "offer-data", "bar", {
  scales: { y: { ticks: { precision: 0 }, title: { display: true, text: "Offers" } } },
});
drawChart("price-chart", "price-data", "bar", {
  indexAxis: "y",
  scales: { x: { title: { display: true, text: "Rupees" } } },
});
''')
    nav(o, P, "Dashboard", "dashboard")

LESSON = lesson(
    title="Dashboard and charts",
    goal="Show sellers their products, offers and practice sales, plus the average price of each category.",
    outcomes=["Use Count, Sum and Avg", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A shop owner looks at one page in the notebook every evening: items left, items sold and money earned. The dashboard is this page.",
    concepts=[("aggregate", "One answer for all rows, such as the sum of all sales."),
              ("annotate", "One answer for each group, such as the average price of each category."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("market/services/stats.py", "    prices = Product", 2, "Average price of each category", ["`values(\"category__name\")` makes one group for each category.", "`Avg(\"price\")` finds the average in the group."]),
          ("market/templates/market/dashboard.html", "{{ stats.offer_chart|", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("market/static/market/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "The box around the canvas has a fixed height."])],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make some offers with two users to see good charts."],
    expected=["Four cards show products, offers to answer, sold items and practice sales", "One chart shows your offers by status", "One chart shows the average price of each category"],
    mistakes=[("The money card shows None", "`Sum` gives `None` for zero rows. Write `or 0` after it."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of products for sale and sold.", "Show how many offers wait for your answer.", "Draw a chart of offers by status.", "Draw a chart of the average price in each category."],
    done=["The numbers change after a practice payment", "A new user sees zeros, not an error"],
    extra="Add a card that shows how many of your products have a high price.",
    quiz=[("What is the difference between aggregate and annotate?", "aggregate gives one answer for all rows; annotate gives one for each group."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why do we write practice next to the money?", "No real money was moved, and the user must know this.")])
